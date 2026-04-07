const fs = require('fs');
const path = require('path');
const https = require('https');

const baseUrl = 'https://controlhub.top/vortexseries/';
const baseDir = '/home/ireddragonicy/Data/projects/controlhub_vortexseries/assets';

// The main JS file containing all the strings
const jsFilePath = path.join(baseDir, 'assets/index-kVq-F6nN.js');
const jsCode = fs.readFileSync(jsFilePath, 'utf8');

// Regex to catch things like "img/dark/global/logo.png" or "lang/en.json"
// Based on typical string literals in the code
const urlRegex = /(?:img|lang|fonts|assets)\/[a-zA-Z0-9_\-\/]+\.(?:png|jpg|jpeg|json|css|ttf|woff|woff2|ico)/g;

let matches = jsCode.match(urlRegex) || [];
// Also add known root files
matches.push('cfg.json', 'sensor.json', 'root.css', 'lang/en.json', 'lang/id.json', 'lang/zh.json');

// Deduplicate
matches = [...new Set(matches)];

function download(relativePath) {
    return new Promise((resolve) => {
        const fullUrl = baseUrl + relativePath;
        const destPath = path.join(baseDir, relativePath);
        
        // Skip if already exists and has size > 0
        if (fs.existsSync(destPath) && fs.statSync(destPath).size > 0) {
            console.log(`[SKIPPED] ${relativePath} (Already exists)`);
            return resolve(true);
        }

        // Create folder
        fs.mkdirSync(path.dirname(destPath), { recursive: true });

        https.get(fullUrl, (res) => {
            if (res.statusCode === 200) {
                const file = fs.createWriteStream(destPath);
                res.pipe(file);
                file.on('finish', () => {
                    file.close();
                    console.log(`[OK] Downloaded: ${relativePath}`);
                    resolve(true);
                });
            } else {
                console.error(`[FAIL] 404/Error: ${relativePath} (${res.statusCode})`);
                resolve(false);
            }
        }).on('error', (err) => {
            console.error(`[ERROR] Request failed: ${relativePath} - ${err.message}`);
            resolve(false);
        });
    });
}

async function run() {
    console.log(`Found ${matches.length} potential files to download...`);
    
    // We also need to loop through 1..10 or common colors for things like img/devices/mouse/7c09.png
    // Actually the JS uses dynamic IDs for device images, let's hardcode some common ones we saw
    const extraFiles = [
        'img/devices/mouse/7c09.png',
        'img/devices/mouse/1.png',
        'img/devices/mouse/2.png',
        'img/devices/mouse/3.png',
        'img/devices/mouse/4.png',
        'img/devices/mouse/5.png',
        'img/devices/mouse/6.png',
        'img/devices/mouse/7.png',
        'img/devices/mouse/8.png',
        'img/devices/mouse/9.png',
        'img/common/8000.png',
        'img/common/1000.png',
        'img/common/4000.png'
    ];
    
    matches.push(...extraFiles);
    matches = [...new Set(matches)];

    let successCount = 0;
    let failCount = 0;

    for (let i = 0; i < matches.length; i++) {
        const file = matches[i];
        const ok = await download(file);
        if (ok) successCount++;
        else failCount++;
    }

    console.log(`\nFinished! Success: ${successCount}, Failed: ${failCount}`);
}

run();
