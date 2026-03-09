const fs = require('fs');
const path = require('path');

function walk(dir, callback) {
    fs.readdirSync(dir).forEach(f => {
        let dirPath = path.join(dir, f);
        let isDirectory = fs.statSync(dirPath).isDirectory();
        isDirectory ? walk(dirPath, callback) : callback(path.join(dir, f));
    });
}

const replacements = [
    { search: /#3b82f6/gi, replace: '#D8CFBC' }, // blue -> beige
    { search: /rgba\(59,\s*130,\s*246/gi, replace: 'rgba(216, 207, 188' }, // blue rgba -> beige rgba
    { search: /10,\s*15,\s*26/gi, replace: '17, 18, 13' }, // old bg-primary rgb -> new bg-primary rgb
    { search: /#8b5cf6/gi, replace: '#565449' }, // purple -> olive
    { search: /#22d3ee/gi, replace: '#D8CFBC' }, // cyan -> beige
];

walk('e:/Projects aplha/RICS MVP/frontend/src', function (filePath) {
    if (filePath.endsWith('.tsx') || filePath.endsWith('.ts')) {
        let content = fs.readFileSync(filePath, 'utf8');
        let newContent = content;
        replacements.forEach(r => {
            newContent = newContent.replace(r.search, r.replace);
        });
        if (content !== newContent) {
            fs.writeFileSync(filePath, newContent, 'utf8');
            console.log('Updated: ' + filePath);
        }
    }
});
