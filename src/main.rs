use axum::{
    body::Body,
    http::{header, StatusCode, Uri},
    response::{IntoResponse, Response},
    routing::get,
    Router,
};
use rust_embed::RustEmbed;
use std::net::SocketAddr;
use std::process::Command;
use std::{fs, env};

#[derive(RustEmbed)]
#[folder = "assets/"]
struct Asset;

async fn static_handler(uri: Uri) -> impl IntoResponse {
    let mut path = uri.path().trim_start_matches('/').to_string();

    if path.is_empty() {
        path = "index.html".to_string();
    }

    println!("Requested path: {}", path);

    match Asset::get(path.as_str()) {
        Some(content) => {
            let mime = mime_guess::from_path(&path).first_or_octet_stream();
            Response::builder()
                .status(StatusCode::OK)
                .header(header::CONTENT_TYPE, mime.as_ref())
                .body(Body::from(content.data.into_owned()))
                .unwrap()
        }
        None => {
            println!("404 NOT FOUND: {}", path);
            Response::builder()
                .status(StatusCode::NOT_FOUND)
                .body(Body::from("404 Not Found"))
                .unwrap()
        }
    }
}

#[tokio::main]
async fn main() {
    // Set up the Axum Router
    let app = Router::new().fallback(get(static_handler));
    
    // Bind to an available port
    let addr = SocketAddr::from(([127, 0, 0, 1], 0));
    let listener = tokio::net::TcpListener::bind(addr).await.expect("Failed to bind port");
    let port = listener.local_addr().unwrap().port();
    let url = format!("http://localhost:{}", port);
    
    println!("Server running on {}", url);

    // Spawn the web server in the background
    tokio::spawn(async move {
        axum::serve(listener, app).await.unwrap();
    });

    // Write a temporary Electron main.js script
    let temp_dir = env::temp_dir().join(format!("vortex_app_{}", std::process::id()));
    fs::create_dir_all(&temp_dir).expect("Failed to create temp directory");
    
    let main_js_content = format!(r#"
const {{ app, BrowserWindow }} = require('electron')

function createWindow () {{
  const mainWindow = new BrowserWindow({{
    width: 1280,
    height: 720,
    autoHideMenuBar: true,
    title: "Vortex Control Hub",
    webPreferences: {{
      nodeIntegration: false,
      contextIsolation: true
    }}
  }})

  mainWindow.webContents.session.setPermissionCheckHandler((webContents, permission, requestingOrigin, details) => {{
    if (permission === 'hid') return true;
    return false;
  }})

  mainWindow.webContents.session.setDevicePermissionHandler((details) => {{
    if (details.deviceType === 'hid') return true;
    return false;
  }})

  mainWindow.webContents.session.on('select-hid-device', (event, details, callback) => {{
    event.preventDefault();
    if (details.deviceList && details.deviceList.length > 0) {{
      // Look for the vortex IDs
      const targetDevice = details.deviceList.find(d => 
        (d.vendorId === 0x3554 && d.productId === 0xf517) ||
        (d.vendorId === 0x0c45 && d.productId === 0x5004)
      )
      if (targetDevice) {{
        callback(targetDevice.deviceId)
      }} else {{
        callback(details.deviceList[0].deviceId)
      }}
    }} else {{
      callback(null)
    }}
  }})

  mainWindow.loadURL('{}')
}}

app.whenReady().then(() => {{
  createWindow()
  app.on('activate', function () {{
    if (BrowserWindow.getAllWindows().length === 0) createWindow()
  }})
}})

app.on('window-all-closed', function () {{
  app.quit()
}})
"#, url);

    let js_path = temp_dir.join("main.js");
    fs::write(&js_path, main_js_content).expect("Failed to write temporary main.js");

    // Spawn system electron
    let mut child = Command::new("electron")
        .arg("--no-sandbox") // Wajib di Linux (menghindari error jika dijalankan sbg root/beberapa config Wayland)
        .arg(&js_path)
        .spawn()
        .expect("Failed to start electron from /usr/bin/electron. Is electron installed?");

    // Wait for the electron window to be closed
    let _ = child.wait();
    
    // Clean up temporary files gracefully
    let _ = fs::remove_dir_all(temp_dir);
}
