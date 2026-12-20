import os

svg_content = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1400 900" width="100%" height="100%" style="background:#0b0f19; font-family:'Segoe UI', system-ui, -apple-system, sans-serif;">
  <defs>
    <linearGradient id="gradCard" x1="0%" y1="0%" x2="100%" y2="100%">
      <stop offset="0%" stop-color="#161f36"/>
      <stop offset="100%" stop-color="#0e1526"/>
    </linearGradient>
    <linearGradient id="gradAwsOrange" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#FF9900"/>
      <stop offset="100%" stop-color="#FF6600"/>
    </linearGradient>
    <linearGradient id="gradBlue" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#00A4E4"/>
      <stop offset="100%" stop-color="#0073BB"/>
    </linearGradient>
    <linearGradient id="gradPurple" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#A855F7"/>
      <stop offset="100%" stop-color="#7E22CE"/>
    </linearGradient>
    <linearGradient id="gradGreen" x1="0%" y1="0%" x2="100%" y2="0%">
      <stop offset="0%" stop-color="#10B981"/>
      <stop offset="100%" stop-color="#059669"/>
    </linearGradient>
    <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
      <feGaussianBlur stdDeviation="6" result="blur" />
      <feComposite in="SourceGraphic" in2="blur" operator="over" />
    </filter>
  </defs>

  <!-- TITLE HEADER -->
  <rect x="0" y="0" width="1400" height="90" fill="#0d1322" stroke="#1f2d4d" stroke-width="1.5"/>
  <circle cx="50" cy="45" r="22" fill="url(#gradAwsOrange)"/>
  <text x="50" y="52" fill="#fff" font-size="20" font-weight="900" text-anchor="middle">AWS</text>
  <text x="85" y="42" fill="#ffffff" font-size="24" font-weight="bold">SAA-C03 Masterclass: High-Throughput Real-Time Betting Platform</text>
  <text x="85" y="66" fill="#94A3B8" font-size="14">Enterprise Architektur: Ultra-Low Latency Live Odds, SQS FIFO Decoupling &amp; Multi-AZ Zero-Loss Persistence</text>
  <rect x="1220" y="28" width="140" height="34" rx="17" fill="#1e293b" stroke="#38bdf8" stroke-width="1.5"/>
  <text x="1290" y="50" fill="#38bdf8" font-size="13" font-weight="600" text-anchor="middle">EPISODE 01: SAA-C03</text>

  <!-- ================= ZONE 1: EDGE & INGRESS ================= -->
  <rect x="30" y="120" width="280" height="740" rx="12" fill="url(#gradCard)" stroke="#1e293b" stroke-width="1.5"/>
  <text x="50" y="155" fill="#38BDF8" font-size="16" font-weight="bold">1. EDGE &amp; INGRESS LAYER</text>
  <text x="50" y="175" fill="#64748B" font-size="12">Globale Verteilung &amp; DDoS Schutz</text>

  <!-- Route 53 -->
  <g transform="translate(50, 200)">
    <rect width="240" height="90" rx="8" fill="#1e293b" stroke="#00A4E4" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradBlue)"/>
    <text x="35" y="51" fill="#fff" font-size="14" font-weight="bold" text-anchor="middle">R53</text>
    <text x="70" y="38" fill="#fff" font-size="14" font-weight="bold">Amazon Route 53</text>
    <text x="70" y="58" fill="#94A3B8" font-size="11">Latency Routing + Health Checks</text>
    <text x="70" y="74" fill="#38BDF8" font-size="10">Failover nach Sekundärregion</text>
  </g>

  <!-- CloudFront & WAF -->
  <g transform="translate(50, 315)">
    <rect width="240" height="110" rx="8" fill="#1e293b" stroke="#A855F7" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradPurple)"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">CF</text>
    <text x="70" y="38" fill="#fff" font-size="14" font-weight="bold">CloudFront &amp; AWS WAF</text>
    <text x="70" y="58" fill="#94A3B8" font-size="11">Edge Caching für Live-Scoreboard</text>
    <text x="70" y="74" fill="#E2E8F0" font-size="10">WAF Rate Limiting gegen Bots</text>
    <text x="70" y="90" fill="#F43F5E" font-size="10">DDoS Shield Standard/Advanced</text>
  </g>

  <!-- API Gateway WebSocket & REST -->
  <g transform="translate(50, 450)">
    <rect width="240" height="130" rx="8" fill="#1e293b" stroke="#FF9900" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradAwsOrange)"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">API</text>
    <text x="70" y="36" fill="#fff" font-size="14" font-weight="bold">Amazon API Gateway</text>
    <text x="70" y="56" fill="#38BDF8" font-size="11">⚡ WebSocket: Live Odds Push</text>
    <text x="70" y="74" fill="#F59E0B" font-size="11">📥 REST / HTTP: Place Bet API</text>
    <text x="70" y="94" fill="#94A3B8" font-size="10">Request Validation &amp; Throttling</text>
    <text x="70" y="112" fill="#10B981" font-size="10">Direkte SQS Integration (No Code!)</text>
  </g>

  <!-- Flow explanation 1 -->
  <g transform="translate(50, 610)">
    <rect width="240" height="230" rx="8" fill="#131d33" stroke="#334155" stroke-width="1"/>
    <text x="15" y="25" fill="#F59E0B" font-size="12" font-weight="bold">⚡ ARCHITEKTUR-FALLE 1:</text>
    <text x="15" y="48" fill="#CBD5E1" font-size="11">Warum keine direkte DB-Verbindung?</text>
    <text x="15" y="68" fill="#94A3B8" font-size="10">• 100.000 Wetten/Sekunde beim Elfmeter</text>
    <text x="15" y="86" fill="#94A3B8" font-size="10">• Datenbank-Verbindungen (Connection Pool)</text>
    <text x="15" y="102" fill="#94A3B8" font-size="10">  würden sofort kollabieren.</text>
    <text x="15" y="124" fill="#10B981" font-size="11" font-weight="bold">Lösung: Entkopplung mit SQS FIFO!</text>
    <text x="15" y="144" fill="#94A3B8" font-size="10">API Gateway schreibt direkt in die</text>
    <text x="15" y="160" fill="#94A3B8" font-size="10">Queue ohne Compute-Overhead.</text>
    <text x="15" y="186" fill="#38BDF8" font-size="11" font-weight="bold">SAA-C03 Keyword:</text>
    <text x="15" y="206" fill="#E2E8F0" font-size="10">"Asynchronous Decoupling &amp; Backpressure"</text>
  </g>


  <!-- ================= ZONE 2: DECOUPLING & COMPUTE ================= -->
  <rect x="340" y="120" width="350" height="740" rx="12" fill="url(#gradCard)" stroke="#1e293b" stroke-width="1.5"/>
  <text x="360" y="155" fill="#F59E0B" font-size="16" font-weight="bold">2. BUFFERING &amp; COMPUTE LAYER</text>
  <text x="360" y="175" fill="#64748B" font-size="12">Entkopplung &amp; Autonome Worker</text>

  <!-- SQS FIFO -->
  <g transform="translate(360, 200)">
    <rect width="310" height="115" rx="8" fill="#1e293b" stroke="#FF6600" stroke-width="2"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradAwsOrange)"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">SQS</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">Amazon SQS FIFO Queue</text>
    <text x="70" y="55" fill="#10B981" font-size="11">Strict In-Order: First-In-First-Out</text>
    <text x="70" y="73" fill="#38BDF8" font-size="11">Deduplication ID: Keine Doppel-Wetten</text>
    <text x="70" y="91" fill="#94A3B8" font-size="10">MessageGroupID: Sequenz pro Match / User</text>
    <text x="70" y="105" fill="#E2E8F0" font-size="9">Dead-Letter Queue (DLQ) für ungültige Wetten</text>
  </g>

  <!-- Compute: ECS Fargate / Lambda -->
  <g transform="translate(360, 340)">
    <rect width="310" height="135" rx="8" fill="#1e293b" stroke="#10B981" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradGreen)"/>
    <text x="35" y="51" fill="#fff" font-size="12" font-weight="bold" text-anchor="middle">ECS</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">ECS Fargate &amp; Lambda Consumer</text>
    <text x="70" y="55" fill="#94A3B8" font-size="11">Containerisierte Worker in Auto Scaling Group</text>
    <text x="70" y="73" fill="#38BDF8" font-size="11">Scaling Metric: SQS ApproximateNumberOfMessages</text>
    <text x="70" y="93" fill="#CBD5E1" font-size="10">1. Prüft Wettquote in ElastiCache</text>
    <text x="70" y="111" fill="#CBD5E1" font-size="10">2. Führt Transaktion in DynamoDB aus</text>
    <text x="70" y="125" fill="#F59E0B" font-size="9">3. Sendet Bestätigung via WebSocket Push</text>
  </g>

  <!-- Kinesis Stream for Odds Updates -->
  <g transform="translate(360, 500)">
    <rect width="310" height="95" rx="8" fill="#1e293b" stroke="#00A4E4" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradBlue)"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">KIN</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">Amazon Kinesis Data Streams</text>
    <text x="70" y="55" fill="#94A3B8" font-size="11">Echtzeit Quoten-Feeds von Buchmachern</text>
    <text x="70" y="73" fill="#10B981" font-size="11">Multi-Consumer (Bet Engine + Risk Analytics)</text>
    <text x="70" y="88" fill="#E2E8F0" font-size="9">Shards skalieren dynamisch mit Last</text>
  </g>

  <!-- Exam Tip Box -->
  <g transform="translate(360, 620)">
    <rect width="310" height="220" rx="8" fill="#131d33" stroke="#334155" stroke-width="1"/>
    <text x="15" y="25" fill="#FF9900" font-size="12" font-weight="bold">💡 EXAM TIP: SQS vs KINESIS</text>
    <text x="15" y="50" fill="#CBD5E1" font-size="11">Wann nimmt man SQS und wann Kinesis?</text>
    <text x="15" y="72" fill="#38BDF8" font-size="10">• SQS FIFO:</text>
    <text x="25" y="90" fill="#94A3B8" font-size="10">1 Nachricht = 1 Konsument verarbeitet und löscht.</text>
    <text x="25" y="106" fill="#94A3B8" font-size="10">Perfekt für Wettplatzierung &amp; Zahlungen!</text>
    <text x="15" y="128" fill="#00A4E4" font-size="10">• Kinesis Data Streams:</text>
    <text x="25" y="146" fill="#94A3B8" font-size="10">Mehrere unabhängige Konsumenten lesen denselben</text>
    <text x="25" y="162" fill="#94A3B8" font-size="10">Datenstrom (z.B. Live Odds Engine + Betrugs-KI).</text>
    <text x="25" y="178" fill="#94A3B8" font-size="10">Nachrichten bleiben im Stream erhalten (Replay!).</text>
    <text x="15" y="204" fill="#10B981" font-size="10" font-weight="bold">Kommt in mindestens 4 Exam-Fragen vor!</text>
  </g>


  <!-- ================= ZONE 3: PERSISTENCE & CACHE ================= -->
  <rect x="720" y="120" width="350" height="740" rx="12" fill="url(#gradCard)" stroke="#1e293b" stroke-width="1.5"/>
  <text x="740" y="155" fill="#10B981" font-size="16" font-weight="bold">3. IN-MEMORY &amp; DATA TIER</text>
  <text x="740" y="175" fill="#64748B" font-size="12">Ultra-Low Latency &amp; ACID Garantie</text>

  <!-- ElastiCache Redis -->
  <g transform="translate(740, 200)">
    <rect width="310" height="110" rx="8" fill="#1e293b" stroke="#F43F5E" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="#F43F5E"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">RED</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">ElastiCache for Redis</text>
    <text x="70" y="55" fill="#38BDF8" font-size="11">Cluster Mode Enabled (Sharding)</text>
    <text x="70" y="73" fill="#10B981" font-size="11">Multi-AZ mit automatischem Failover</text>
    <text x="70" y="91" fill="#94A3B8" font-size="10">Sub-Millisekunden Latenz für Live Quoten</text>
    <text x="70" y="103" fill="#E2E8F0" font-size="9">Read Replicas entlasten primäre Master Nodes</text>
  </g>

  <!-- DynamoDB -->
  <g transform="translate(740, 335)">
    <rect width="310" height="115" rx="8" fill="#1e293b" stroke="#00A4E4" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradBlue)"/>
    <text x="35" y="51" fill="#fff" font-size="12" font-weight="bold" text-anchor="middle">DDB</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">Amazon DynamoDB</text>
    <text x="70" y="55" fill="#10B981" font-size="11">TransactWriteItems: All-or-Nothing Balance</text>
    <text x="70" y="73" fill="#F59E0B" font-size="11">On-Demand Capacity für unvorhersehbare Last</text>
    <text x="70" y="91" fill="#94A3B8" font-size="10">DynamoDB Streams triggert Benachrichtigungen</text>
    <text x="70" y="105" fill="#38BDF8" font-size="9">Global Tables für Multi-Region Active-Active</text>
  </g>

  <!-- Aurora PostgreSQL -->
  <g transform="translate(740, 475)">
    <rect width="310" height="115" rx="8" fill="#1e293b" stroke="#A855F7" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradPurple)"/>
    <text x="35" y="51" fill="#fff" font-size="12" font-weight="bold" text-anchor="middle">AUR</text>
    <text x="70" y="35" fill="#fff" font-size="14" font-weight="bold">Amazon Aurora Multi-AZ</text>
    <text x="70" y="55" fill="#38BDF8" font-size="11">1 Writer + bis zu 15 Read Replicas</text>
    <text x="70" y="73" fill="#10B981" font-size="11">Automatisches Storage Scaling bis 128 TB</text>
    <text x="70" y="91" fill="#94A3B8" font-size="10">Finanz-Abrechnung &amp; Regulatorische Audits</text>
    <text x="70" y="105" fill="#CBD5E1" font-size="9">6-fache Daten-Replikation über 3 AZs</text>
  </g>

  <!-- Database Decision Tree -->
  <g transform="translate(740, 615)">
    <rect width="310" height="225" rx="8" fill="#131d33" stroke="#334155" stroke-width="1"/>
    <text x="15" y="25" fill="#38BDF8" font-size="12" font-weight="bold">🎯 ENTSCHEIDUNGSMATRIX DB:</text>
    <text x="15" y="48" fill="#F43F5E" font-size="11" font-weight="bold">Redis:</text>
    <text x="60" y="48" fill="#CBD5E1" font-size="10">Temporäre Quoten &amp; Leaderboards (&lt;1ms)</text>
    <text x="15" y="72" fill="#00A4E4" font-size="11" font-weight="bold">DynamoDB:</text>
    <text x="85" y="72" fill="#CBD5E1" font-size="10">Wett-Tickets &amp; User Wallets (&lt;10ms)</text>
    <text x="15" y="96" fill="#A855F7" font-size="11" font-weight="bold">Aurora:</text>
    <text x="65" y="96" fill="#CBD5E1" font-size="10">Komplexe SQL-Abfragen &amp; Buchhaltung</text>
    <text x="15" y="124" fill="#E2E8F0" font-size="11" font-weight="bold">Wann Aurora Multi-AZ vs Read Replica?</text>
    <text x="15" y="144" fill="#94A3B8" font-size="10">• Multi-AZ = Hohe Verfügbarkeit (Disaster Recovery)</text>
    <text x="15" y="160" fill="#94A3B8" font-size="10">  Synchrone Replikation, automatische Failover-IP.</text>
    <text x="15" y="180" fill="#94A3B8" font-size="10">• Read Replica = Skalierbarkeit für Leseabfragen</text>
    <text x="15" y="196" fill="#94A3B8" font-size="10">  Asynchrone Replikation, entlastet die Haupt-DB.</text>
  </g>


  <!-- ================= ZONE 4: ANALYTICS & RECOVERY ================= -->
  <rect x="1100" y="120" width="270" height="740" rx="12" fill="url(#gradCard)" stroke="#1e293b" stroke-width="1.5"/>
  <text x="1120" y="155" fill="#A855F7" font-size="16" font-weight="bold">4. ANALYTICS &amp; GOV</text>
  <text x="1120" y="175" fill="#64748B" font-size="12">Data Lake &amp; Compliance</text>

  <!-- Kinesis Firehose & S3 -->
  <g transform="translate(1120, 200)">
    <rect width="230" height="120" rx="8" fill="#1e293b" stroke="#FF9900" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradAwsOrange)"/>
    <text x="35" y="51" fill="#fff" font-size="13" font-weight="bold" text-anchor="middle">S3</text>
    <text x="70" y="35" fill="#fff" font-size="13" font-weight="bold">Kinesis Firehose &amp; S3</text>
    <text x="70" y="55" fill="#10B981" font-size="11">Serverless Data Ingestion</text>
    <text x="70" y="73" fill="#94A3B8" font-size="10">Konvertiert in Apache Parquet</text>
    <text x="70" y="91" fill="#38BDF8" font-size="10">S3 Lifecycle: Standard -> Glacier</text>
    <text x="70" y="107" fill="#E2E8F0" font-size="9">7 Jahre Archivierung (Gesetzlich)</text>
  </g>

  <!-- Athena & QuickSight -->
  <g transform="translate(1120, 340)">
    <rect width="230" height="100" rx="8" fill="#1e293b" stroke="#00A4E4" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradBlue)"/>
    <text x="35" y="51" fill="#fff" font-size="12" font-weight="bold" text-anchor="middle">ATH</text>
    <text x="70" y="35" fill="#fff" font-size="13" font-weight="bold">Amazon Athena &amp; QS</text>
    <text x="70" y="55" fill="#38BDF8" font-size="11">Serverless SQL auf S3 Files</text>
    <text x="70" y="73" fill="#94A3B8" font-size="10">Kein ETL oder DB-Laden nötig</text>
    <text x="70" y="89" fill="#10B981" font-size="10">Kosten pro gescanntem Terabyte</text>
  </g>

  <!-- Security & Monitoring -->
  <g transform="translate(1120, 460)">
    <rect width="230" height="120" rx="8" fill="#1e293b" stroke="#10B981" stroke-width="1.5"/>
    <circle cx="35" cy="45" r="20" fill="url(#gradGreen)"/>
    <text x="35" y="51" fill="#fff" font-size="12" font-weight="bold" text-anchor="middle">SEC</text>
    <text x="70" y="35" fill="#fff" font-size="13" font-weight="bold">Security &amp; KMS</text>
    <text x="70" y="55" fill="#10B981" font-size="11">AWS KMS (Envelope Encrypt)</text>
    <text x="70" y="73" fill="#94A3B8" font-size="10">CloudWatch Metrics &amp; Alarms</text>
    <text x="70" y="91" fill="#38BDF8" font-size="10">AWS Secrets Manager (DB Keys)</text>
    <text x="70" y="107" fill="#E2E8F0" font-size="9">AWS CloudTrail (API Auditing)</text>
  </g>

  <!-- SAA-C03 Core Takeaway -->
  <g transform="translate(1120, 605)">
    <rect width="230" height="235" rx="8" fill="#131d33" stroke="#38BDF8" stroke-width="1.5"/>
    <text x="15" y="25" fill="#38BDF8" font-size="12" font-weight="bold">🏆 EXAM SUCCESS RULE:</text>
    <text x="15" y="50" fill="#CBD5E1" font-size="11">"Resilient &amp; Decoupled"</text>
    <text x="15" y="74" fill="#94A3B8" font-size="10">1. Stateless Web/Compute</text>
    <text x="25" y="90" fill="#64748B" font-size="9">Keine Sessions auf EC2</text>
    <text x="15" y="110" fill="#94A3B8" font-size="10">2. Buffer Before Write</text>
    <text x="25" y="126" fill="#64748B" font-size="9">SQS schützt die Datenbank</text>
    <text x="15" y="146" fill="#94A3B8" font-size="10">3. Cache at every Layer</text>
    <text x="25" y="162" fill="#64748B" font-size="9">Edge (CF) &amp; Memory (Redis)</text>
    <text x="15" y="182" fill="#94A3B8" font-size="10">4. Right DB for the Job</text>
    <text x="25" y="198" fill="#64748B" font-size="9">Dynamo (KV) + Aurora (SQL)</text>
    <text x="15" y="222" fill="#10B981" font-size="10" font-weight="bold">50 Real Exam MCQs Below ⬇</text>
  </g>

  <!-- ARROWS BETWEEN ZONES -->
  <!-- Zone 1 to Zone 2 -->
  <path d="M 290 515 L 360 260" stroke="#FF9900" stroke-width="2.5" fill="none" stroke-dasharray="6,4" marker-end="url(#arrow)"/>
  <path d="M 290 515 L 360 410" stroke="#38BDF8" stroke-width="2" fill="none"/>
  
  <!-- Zone 2 to Zone 3 -->
  <path d="M 670 410 L 740 255" stroke="#F43F5E" stroke-width="2.5" fill="none"/>
  <path d="M 670 410 L 740 390" stroke="#00A4E4" stroke-width="2.5" fill="none"/>
  <path d="M 670 410 L 740 530" stroke="#A855F7" stroke-width="2" fill="none"/>

  <!-- Zone 3 to Zone 4 -->
  <path d="M 1050 530 L 1120 260" stroke="#FF9900" stroke-width="2" fill="none" stroke-dasharray="4,4"/>

</svg>
"""

out_dir = r"storage\aws_saa\episodes\ep01_betting_app\diagrams"
os.makedirs(out_dir, exist_ok=True)
svg_path = os.path.join(out_dir, "betstream_architecture.svg")
with open(svg_path, "w", encoding="utf-8") as f:
    f.write(svg_content)

print(f"SVG generated successfully at: {svg_path} (size: {len(svg_content)} bytes)")

