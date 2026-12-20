# -*- coding: utf-8 -*-
"""
Creates HTML player for AWS SAA-C03 Episode 2:
Output: storage/aws_saa/episodes/ep02_50_mcqs/ep02_video_player.html
"""

import os

base_dir = r"storage\aws_saa\episodes\ep02_50_mcqs"
player_path = os.path.join(base_dir, "ep02_video_player.html")

html_content = """<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AWS SAA-C03 Masterclass: Episode 02 Player (50 Exam Dumps)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;600&family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {
      --bg: #090d16;
      --card-bg: #121927;
      --card-border: #1e293b;
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --aws-orange: #FF9900;
      --aws-blue: #00A4E4;
      --success: #10B981;
    }
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body {
      background: var(--bg);
      color: var(--text);
      font-family: 'Inter', system-ui, sans-serif;
      padding-bottom: 60px;
    }
    header {
      background: #0d1424;
      border-bottom: 1px solid var(--card-border);
      padding: 20px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .badge-aws {
      background: linear-gradient(135deg, #FF9900, #FF6600);
      color: #000;
      font-weight: 900;
      font-size: 18px;
      padding: 6px 14px;
      border-radius: 8px;
    }
    .container {
      max-width: 1300px;
      margin: 30px auto;
      padding: 0 24px;
    }
    .player-card {
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      overflow: hidden;
      margin-bottom: 24px;
    }
    video {
      width: 100%;
      height: auto;
      display: block;
      background: #000;
    }
    .player-meta {
      padding: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    .quick-links {
      display: flex;
      gap: 12px;
    }
    .btn-link {
      background: #1e293b;
      color: #38bdf8;
      text-decoration: none;
      padding: 10px 18px;
      border-radius: 8px;
      font-weight: 600;
      font-size: 14px;
      border: 1px solid #334155;
      transition: all 0.2s;
    }
    .btn-link:hover {
      background: var(--success);
      color: #000;
      border-color: var(--success);
    }
    .copy-box {
      background: #0d1424;
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 20px;
      margin-top: 24px;
    }
    pre {
      background: #080c14;
      padding: 14px;
      border-radius: 8px;
      font-family: 'Fira Code', monospace;
      font-size: 13px;
      color: #38bdf8;
      overflow-x: auto;
      margin-top: 10px;
    }
  </style>
</head>
<body>
  <header>
    <div style="display:flex; align-items:center; gap:16px;">
      <span class="badge-aws">AWS</span>
      <div>
        <h1 style="font-size:18px;">SAA-C03 Masterclass: Episode 02 Video Preview</h1>
        <p style="font-size:12px; color:var(--text-muted);">50 Echte Prüfungsfragen Dumps mit Erklärungen &amp; Fallen [100% Deutsch]</p>
      </div>
    </div>
    <div class="quick-links">
      <a href="../ep01_betting_app/aws_betting_app_masterclass.html" class="btn-link">🎯 Interaktives 50-Fragen Quiz</a>
      <a href="../ep01_betting_app/ep01_video_player.html" class="btn-link">🎬 Zu Episode 01 (Architektur)</a>
    </div>
  </header>

  <div class="container">
    <div class="player-card">
      <video controls poster="output/aws_saa_ep02_thumbnail.jpg">
        <source src="output/aws_saa_ep02_50_mcqs_fullhd.mp4" type="video/mp4">
        Dein Browser unterstützt das Video-Tag leider nicht.
      </video>
      <div class="player-meta">
        <div>
          <h2 style="font-size:18px; color:#fff;">Episode 02: 50 Real SAA-C03 Exam Dumps (Full HD 1080p, ~43 min)</h2>
          <p style="font-size:13px; color:var(--text-muted); margin-top:4px;">Hosts: Christoph Bauer (Senior Architect) &amp; Katja Lindner (Cloud Engineer)</p>
        </div>
        <div style="text-align:right;">
          <span style="background:rgba(16,185,129,0.15); color:#10B981; padding:6px 14px; border-radius:20px; font-weight:700; font-size:13px; border:1px solid #10B981;">100% DEUTSCH</span>
        </div>
      </div>
    </div>

    <div class="copy-box">
      <h3 style="font-size:15px; color:#10B981;">📋 YouTube Metadaten für Episode 02 (Bereit zum Veröffentlichen):</h3>
      <p style="font-size:13px; color:var(--text-muted); margin-top:6px;">Titel (unter 100 Zeichen):</p>
      <pre>AWS SAA-C03 Dump: 50 echte Prüfungsfragen mit Erklärungen &amp; Fallen [Deutsch]</pre>

      <p style="font-size:13px; color:var(--text-muted); margin-top:14px;">Tags:</p>
      <pre>AWS SAA-C03, AWS Prüfungsfragen, AWS Dumps Deutsch, Solutions Architect Associate 2026, AWS Zertifizierung lernen, AWS SQS, DynamoDB, Aurora Multi-AZ, Cloud Computing Deutsch, IT Exam Prep</pre>
    </div>
  </div>
</body>
</html>
"""

with open(player_path, "w", encoding="utf-8") as f:
    f.write(html_content)

print(f"Created HTML player at: {player_path}")

