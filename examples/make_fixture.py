#!/usr/bin/env python3
"""
Creates a small, deliberately flawed Node/Express project ("shop-api") for
testing Project Doctor. Fake credentials are assembled at runtime so that no
secret-shaped strings are stored in this repository (GitHub push protection
would otherwise block them).

Usage: python make_fixture.py <target-dir>
"""
import sys
from pathlib import Path

target = Path(sys.argv[1] if len(sys.argv) > 1 else "flawed-shop-api")
(target / "src/routes").mkdir(parents=True, exist_ok=True)

FAKE_DB_PW = "Sup3r" + "S3cretProd!"
FAKE_STRIPE = "sk_" + "live_" + "51HxAbCdEfGhIjKlMnOpQrStUv"
FAKE_AWS = "AKIA" + "IOSFODNN7EXAMPLQ"

files = {
    "package.json": '{ "name": "shop-api", "version": "1.0.0",\n  "dependencies": { "express": "^4.18.0", "mysql2": "^3.0.0", "jsonwebtoken": "^9.0.0", "stripe": "^14.0.0", "cors": "^2.8.5" } }\n',
    ".env": f"DB_PASSWORD={FAKE_DB_PW}\n",
    "src/db.js": f"const mysql = require('mysql2');\nconst pool = mysql.createConnection({{ host: 'db.prod.internal', user: 'root', password: '{FAKE_DB_PW}' }});\nmodule.exports = pool;\n",
    "src/config.js": f'const STRIPE_KEY = "{FAKE_STRIPE}";\nconst AWS = "{FAKE_AWS}";\nmodule.exports = {{ STRIPE_KEY, AWS }};\n',
    "src/routes/orders.js": """const express = require('express');
const cors = require('cors');
const db = require('../db');
const crypto = require('crypto');
const app = express();
app.use(cors());
app.get('/orders/:id', (req, res) => {
  // no auth check: any user can read any order (IDOR)
  db.query("SELECT * FROM orders WHERE id = " + req.params.id, (err, rows) => {
    res.json(rows);
  });
});
app.get('/users', async (req, res) => {
  const users = await db.promise().query('SELECT * FROM users');
  for (const u of users[0]) {
    u.orders = (await db.promise().query('SELECT * FROM orders WHERE user_id = ' + u.id))[0]; // N+1
  }
  res.json(users[0]);
});
app.post('/login', (req, res) => {
  const hash = crypto.createHash('md5').update(req.body.password).digest('hex');
  try { /* ... */ } catch (e) {}
  localStorage.setItem('token', 'abc');
  console.log('login', req.body.password);
});
[1,2].forEach(async (i) => { await db.promise().query('UPDATE stats SET n=n+1'); });
app.listen(3000);
// TODO: add rate limiting
""",
}
for rel, content in files.items():
    (target / rel).write_text(content)
print(f"fixture written to {target.resolve()}")
