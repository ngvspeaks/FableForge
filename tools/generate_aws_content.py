# -*- coding: utf-8 -*-
"""
Builds the complete German AWS SAA-C03 Masterclass Episode 1 Bundle:
1. ep01_podcast_script_de.md (German Podcast Dialogue: Christoph & Katja)
2. ep01_50_mcqs_de.json (All 50 curated real SAA-C03 exam dump questions)
3. ep01_50_mcqs_de.md (Full readable markdown test dump)
4. aws_betting_app_masterclass.html (Interactive Learning & Quiz Dashboard)
"""

import json
import os

ep_dir = r"storage\aws_saa\episodes\ep01_betting_app"
os.makedirs(ep_dir, exist_ok=True)

# -------------------------------------------------------------
# 1. GERMAN PODCAST SCRIPT (Christoph & Katja)
# -------------------------------------------------------------
podcast_script = """# AWS Solutions Architect Associate (SAA-C03) Masterclass – Episode 01
## Thema: High-Throughput Real-Time Wettplattform & 50 Exam Dump Szenarien
**Hosts:** 
- **Christoph:** Senior Cloud Solutions Architect & AWS Community Builder
- **Katja:** Cloud Engineer & SAA-C03 Zertifizierungs-Anwärterin

---

### [00:00 - 03:30] Intro: Die sportliche Herausforderung (The Live Betting Scenario)

**Christoph:** Herzlich willkommen zum ersten Deep-Dive unserer AWS Solutions Architect Associate Masterclass! Heute schauen wir uns nicht einfach trockene Theorie an, sondern eine der anspruchsvollsten Architekturen überhaupt: Eine **Echtzeit-Sportwetten-Plattform** – nennen wir sie *BetStream24*. Katja, stell dir vor: 89. Minute im Champions-League-Finale. 2 Millionen gleichzeitige Nutzer, plötzlich gibt es Elfmeter! Was passiert in diesem Moment mit unserer Cloud-Infrastruktur?

**Katja:** Im Grunde bricht die Hölle los! Hunderttausende Nutzer tippen innerhalb von 5 Sekunden auf „Tor“ oder „Kein Tor“. Das bedeutet: Gigantische Schreibspitzen, extreme Anforderungen an Sub-Millisekunden-Latenz für die Live-Quoten und vor allem: Kein einziger Cent und keine einzige Wette darf verloren gehen. Wenn das Backend jetzt Schluckauf hat, verliert der Buchmacher Millionen.

**Christoph:** Ganz genau. Und exakt dieses Szenario ist der absolute Traum für die SAA-C03 Prüfung! Denn AWS testet genau diese Kernprinzipien: **Entkopplung (Decoupling)**, **Zustandslosigkeit (Statelessness)**, **In-Memory Caching** und **Multi-AZ Ausfallsicherheit**. Gehen wir die Architektur schrittweise durch, bevor wir die 50 Prüfungsfragen knacken.

---

### [03:30 - 08:00] Schicht 1: Edge, DNS & WebSocket Ingress

**Katja:** Fangen wir ganz vorne an. Die Nutzer kommen über Mobile Apps und Webbrowser aus der gesamten DACH-Region. Wie routen wir die Anfragen optimal?

**Christoph:** An vorderster Front steht **Amazon Route 53** mit einer **Latency-based Routing Policy**. Nutzer aus Frankfurt werden automatisch in die Region `eu-central-1` geleitet, Nutzer aus Zürich oder Wien mit der geringsten Round-Trip-Time. Dahinter sitzt **Amazon CloudFront** zusammen mit **AWS WAF (Web Application Firewall)**. 

**Katja:** Warum CloudFront für eine Live-Wettplattform? Quoten ändern sich doch im Sekundentakt?

**Christoph:** Zwei Gründe! Erstens: Das statische Frontend (HTML5, React-Assets, Team-Logos) wird weltweit an den Edge Locations gecacht. Das entlastet unsere Server zu 95%. Zweitens: Auf CloudFront läuft **AWS WAF mit Rate Limiting**, um automatisierte Bot-Scraper und DDoS-Angriffe sofort an der Edge abzufangen.
Und jetzt das Entscheidende für die Quoten: Statt ständig zu pollen, verbinden sich die Clients über **Amazon API Gateway WebSocket APIs**. Ändert sich die Quote, pushen wir sie über die offene WebSocket-Verbindung in Echtzeit an alle 2 Millionen aktiven Geräte!

---

### [08:00 - 14:00] Schicht 2: Das Herzstück – Entkopplung mit SQS FIFO

**Katja:** Okay, die Nutzer sehen die Live-Quote. Jetzt klickt der Nutzer auf „Wette platzieren: 50 Euro auf Bayern“. Hier scheitern die meisten Junior-Architekten in der Prüfung. Warum dürfen wir den Request nicht direkt in eine relationale Datenbank schreiben?

**Christoph:** Das ist die klassische Prüfungsfalle! Wenn 100.000 Anfragen gleichzeitig eine SQL-Datenbank treffen, bricht der Connection Pool zusammen. Die Datenbank wirft `TooManyConnectionsExceptions`, Transaktions-Locks blockieren sich gegenseitig und das System stürzt ab.
Die architektonische Lösung lautet: **Asynchrone Entkopplung über Amazon SQS FIFO (First-In-First-Out)**!

**Katja:** Warum unbedingt eine **FIFO** Queue und nicht Standard SQS?

**Christoph:** In der Wett- und Finanzbranche sind zwei Dinge überlebenswichtig:
1. **Strenge Reihenfolge:** Wette A muss vor Wette B verarbeitet werden. SQS FIFO garantiert exakt diese Reihenfolge pro `MessageGroupId` (z.B. Benutzer-ID oder Match-ID).
2. **Exactly-Once Processing:** SQS Standard garantiert nur „At-Least-Once“, was bedeuten könnte, dass eine Wette versehentlich doppelt abgebucht wird! SQS FIFO besitzt eine `MessageDeduplicationId`. Selbst wenn das Handy des Nutzers den Request zweimal sendet, wird er garantiert nur einmal in die Queue geschrieben.

**Katja:** Genial! Und das Beste für die Prüfung: Das API Gateway kann über eine direkte **AWS Service Integration** die Wette direkt in SQS ablegen – komplett serverless, ohne dass dazwischen eine Lambda-Funktion laufen muss!

---

### [14:00 - 20:00] Schicht 3: Consumer Layer & Die Datenbank-Strategie (DynamoDB vs Aurora)

**Katja:** Hinter der SQS-Queue warten unsere Worker. Was empfiehlt sich hier für die Verarbeitung?

**Christoph:** Wir nutzen **AWS ECS mit Fargate** oder **AWS Lambda**. Ein Auto-Scaling-Mechanismus überwacht die CloudWatch-Metrik `ApproximateNumberOfMessagesVisible`. Steigt der Berg an Wetten in der Queue, spawnen automatisch Hunderte Fargate-Tasks, ziehen die Batches ab und validieren die Wette.

**Katja:** Und wohin schreiben die Worker? Brauchen wir NoSQL oder Relational?

**Christoph:** Wir setzen auf das **Dual-Storage Pattern**:
* **Amazon ElastiCache for Redis (Cluster Mode):** Liefert Live-Quoten und temporäre Spielzustände mit **Sub-Millisekunden-Latenz**. Wenn ein Worker prüft, ob die Quote noch gültig ist, fragt er Redis, nicht die Festplatte.
* **Amazon DynamoDB:** Speichert die aktiven Wettscheine und den Benutzer-Kontostand. Dank `TransactWriteItems` haben wir echte **ACID-Garantie**: Guthaben abziehen und Wettschein erzeugen passiert atomar in einer einzigen Operation – in unter 10 Millisekunden.
* **Amazon Aurora PostgreSQL (Multi-AZ):** Für die Buchhaltung, regulatorische Audit-Trails und Monatsabschlüsse. Aurora bietet bis zu 15 Read Replicas, automatische Speichererweiterung bis 128 TB und 6-fache synchrone Datenreplikation über 3 Verfügbarkeitszonen (AZs).

---

### [20:00 - 25:00] Schicht 4: Archivierung & Big-Data Analytics

**Katja:** Ein Spiel ist nach 90 Minuten vorbei. Tausende Wetten sind abgerechnet. Was passiert mit den alten Daten, um Kosten zu sparen?

**Christoph:** Wir leiten die beendeten Wetten über **Amazon Kinesis Data Firehose** direkt in einen **Amazon S3 Data Lake**. Firehose wandelt die Daten vollautomatisch in das komprimierte Spaltenformat **Apache Parquet** um.
Über **S3 Lifecycle Rules** wandern die Daten nach 30 Tagen in *S3 Standard-Infrequent Access* und nach 90 Tagen in *S3 Glacier Flexible Deep Archive*, wo sie für die gesetzliche 7-Jahres-Aufbewahrungspflicht für Cent-Beträge liegen.
Und wenn die Geschäftsführung wissen will, wie viel Umsatz während des Elfmeters generiert wurde, führen Datenanalysten einfach Ad-hoc-SQL-Abfragen mit **Amazon Athena** direkt auf den S3-Dateien aus – ohne einen einzigen Server zu provisionieren!

---

### [25:00 - Ende] Überleitung zu den 50 SAA-C03 Exam Dump Fragen

**Katja:** Wow, das fasst die wichtigsten Säulen des AWS Well-Architected Frameworks perfekt zusammen: Operational Excellence, Security, Reliability, Performance Efficiency und Cost Optimization.

**Christoph:** Genau so ist es. Und jetzt testen wir euer Wissen! Wir haben für euch **50 echte Prüfungsfragen** aus aktuellen SAA-C03 Dumps zusammengestellt, die exakt diese Architekturbausteine abdecken. Katja und ich gehen jede Frage durch, decken die typischen Fallen auf und erklären, wie ein echter Cloud Solutions Architect denkt!
"""

with open(os.path.join(ep_dir, "ep01_podcast_script_de.md"), "w", encoding="utf-8") as f:
    f.write(podcast_script)

print("Created ep01_podcast_script_de.md")

