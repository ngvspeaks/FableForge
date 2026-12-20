# AWS Solutions Architect Associate (SAA-C03) – Real Exam Dump
## Thema: High-Throughput Real-Time Wettplattform & Event-Driven Architecture
**50 handverlesene Prüfungsfragen mit detaillierten deutschen Architekten-Erklärungen und Prüfungsfallen.**

---
### Frage 1: [Compute & High Availability]
**Szenario:** Ein Online-Wettbüro betreibt eine Webanwendung auf Amazon EC2-Instanzen hinter einem Application Load Balancer (ALB). Während wichtiger Fußballspiele explodiert der Datenverkehr plötzlich innerhalb weniger Sekunden. Welche Auto-Scaling-Richtlinie sollte der Solutions Architect konfigurieren, um am schnellsten auf unvorhersehbare Lastspitzen zu reagieren?

- **(A)** Eine Simple Scaling Policy basierend auf der durchschnittlichen CPU-Auslastung der letzten 15 Minuten.
- **(B)** Eine Target Tracking Scaling Policy mit einer Zielauslastung von 50% CPU-Nutzung.
- **(C)** Eine Step Scaling Policy basierend auf CloudWatch-Alarmen mit einer kurzen Aggregationsperiode von 1 Minute.
- **(D)** Scheduled Scaling basierend auf den Spielplänen der Bundesliga.

**Richtige Antwort: (C)**

💡 **Die Architekten-Erklärung:**
Step Scaling reagiert am flexibelsten und schnellsten auf plötzliche Lastspitzen, da abgestufte Skalierungsschritte (z. B. +2 Instanzen bei 60% CPU, +10 Instanzen bei 80% CPU) ohne Cooldown-Verzögerung sofort ausgeführt werden. Target Tracking ist hervorragend für gleichmäßig ansteigende Last, reagiert bei extremen Bursts jedoch träger als gezielte Step-Regeln mit 1-Minuten-CloudWatch-Perioden.

⚠️ **Prüfungsfalle:**
Falle: 'Scheduled Scaling' (D) hilft nur bei vorab planbaren Zeiten, nicht aber bei unvorhersehbaren Ereignissen (z. B. Verlängerung oder Elfmeterschießen). Simple Scaling (A) blockiert durch den Cooldown-Timer weitere Instanzen, bis der erste Timer abgelaufen ist.

---

### Frage 2: [Compute & High Availability]
**Szenario:** Die Backend-Engine für die Wettabrechnung läuft auf Amazon ECS. Die Architektur verlangt, dass während Spitzenzeiten Hunderte Container innerhalb von 30 Sekunden gestartet werden, ohne dass das Team das zugrundeliegende Betriebssystem, Patching oder Server-Kapazitäten verwalten muss. Welche Lösung minimiert den betrieblichen Aufwand (least operational overhead)?

- **(A)** Amazon ECS mit EC2 Launch Type und konfiguriertem EC2 Auto Scaling.
- **(B)** Amazon ECS mit AWS Fargate Launch Type.
- **(C)** Kubernetes auf Amazon EC2 Instanzen mit Keda Autoscaler.
- **(D)** Amazon EKS mit Fargate Profiles und manueller Node-Group-Skalierung.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
AWS Fargate ist die serverlose Compute-Engine für Container. Sie erfordert keinerlei Serververwaltung, OS-Patching oder Kapazitätsplanung. Bei Lastspitzen startet Fargate Container direkt auf AWS-verwalteter Infrastruktur und erfüllt das Kriterium 'least operational overhead' perfekt.

⚠️ **Prüfungsfalle:**
Falle: EC2 Launch Type (A) verlangt das Verwalten von EC2-Instanzen, AMI-Updates und Auto-Scaling-Gruppen. EKS (D) hat deutlich mehr Management-Overhead als natives ECS Fargate.

---

### Frage 3: [Compute & High Availability]
**Szenario:** Eine Wettplattform muss extrem hohe Netzwerkdurchsätze bei minimaler Latenz im Mikrosekundenbereich bewältigen. Die Anwendung empfängt Millionen roher TCP-Verbindungen von weltweiten Wettterminals. Welcher Load Balancer sollte gewählt werden?

- **(A)** Application Load Balancer (ALB)
- **(B)** Network Load Balancer (NLB)
- **(C)** Classic Load Balancer (CLB)
- **(D)** Gateway Load Balancer (GWLB)

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Network Load Balancer (NLB) arbeitet auf Layer 4 (Transport Layer - TCP/UDP) und ist für Millionen Anfragen pro Sekunde bei extrem niedrigen Latenzen (Mikrosekunden) und statischen IP-Adressen (Elastic IPs pro AZ) ausgelegt.

⚠️ **Prüfungsfalle:**
Falle: ALB (A) arbeitet auf Layer 7 (HTTP/HTTPS) und führt Paketinspektionen durch, was eine geringfügig höhere Latenz mit sich bringt. GWLB (D) dient zur Einbindung von Drittanbieter-Firewalls/Appliances.

---

### Frage 4: [Compute & High Availability]
**Szenario:** Ein Solutions Architect entwirft eine Multi-Tier-Architektur für eine Wettanwendung in der Region Frankfurt (eu-central-1). Welche Konfiguration garantiert Hochverfügbarkeit (High Availability) gegen den Ausfall eines gesamten Rechenzentrums?

- **(A)** Bereitstellung aller EC2-Instanzen in einer einzigen Availability Zone mit Placement Group 'Cluster'.
- **(B)** Bereitstellung von EC2-Instanzen über mindestens zwei Availability Zones hinter einem Application Load Balancer.
- **(C)** Nutzung einer einzelnen EC2-Instanz des Typs u-12tb1.112metal in Verbindung mit täglichen EBS-Snapshots.
- **(D)** Replikation von Instanzen über Frankfurt (eu-central-1) und Irland (eu-west-1) mit synchronem Datenbank-Write.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Das Grundprinzip von High Availability in AWS ist die Verteilung von zustandslosen Compute-Instanzen über mindestens zwei (besser drei) getrennte Availability Zones (AZs) innerhalb derselben Region hinter einem multi-AZ-fähigen Load Balancer.

⚠️ **Prüfungsfalle:**
Falle: Ein Cluster Placement Group (A) packt Instanzen physisch nah zusammen für Low Latency, erhöht aber das Ausfallrisiko (Single Point of Failure). Synchroner Write über zwei Regionen (D) scheitert an physikalischer Netzwerklatenz.

---

### Frage 5: [Compute & High Availability]
**Szenario:** Die Wettplattform möchte Kosten für unkritische Batch-Worker senken, die historische Rennergebnisse analysieren. Die Jobs können unterbrochen werden und laufen nachts für 4 Stunden. Welche EC2-Kaufoption bietet die maximale Kostenersparnis?

- **(A)** On-Demand Instances
- **(B)** Reserved Instances (3 Jahre, All Upfront)
- **(C)** Spot Instances
- **(D)** Dedicated Hosts

**Richtige Antwort: (C)**

💡 **Die Architekten-Erklärung:**
Spot Instances bieten bis zu 90% Rabatt gegenüber On-Demand-Preisen und sind ideal für fehlertolerante, zustandslose und unterbrechbare Batch-Workloads.

⚠️ **Prüfungsfalle:**
Falle: Reserved Instances (B) bieten zwar hohe Rabatte, verpflichten aber zu 1 oder 3 Jahren kontinuierlicher Zahlung. Für temporäre Batch-Jobs, die nur 4 Stunden laufen, sind Spot Instances unschlagbar günstig.

---

### Frage 6: [Compute & High Availability]
**Szenario:** Eine Auto Scaling Gruppe (ASG) soll neue EC2-Instanzen innerhalb von 20 Sekunden startbereit machen. Aktuell dauert der Start 8 Minuten, weil ein User-Data-Bash-Skript beim Booten Docker-Images zieht, Software-Pakete kompiliert und Daten herunterlädt. Wie sollte der Architect die Startzeit optimieren?

- **(A)** Die EC2-Instanzgröße auf c5.18xlarge erhöhen, damit das Bash-Skript schneller läuft.
- **(B)** Ein Golden AMI mit EC2 Image Builder erstellen, das alle Pakete, Docker-Images und Abhängigkeiten vorinstalliert hat.
- **(C)** Ein Lambda-Skript schreiben, das alle 5 Minuten Instanzen im Voraus startet.
- **(D)** Das User Data Skript durch einen Cronjob auf der Instanz ersetzen.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Ein 'Golden AMI' (vorgebackenes Image) enthält bereits alle Bibliotheken, Docker-Images und Konfigurationen. Beim Start muss die ASG keine Zeit für Downloads oder Installationen verschwenden; die Instanz bootet und ist sofort einsatzbereit.

⚠️ **Prüfungsfalle:**
Falle: Größere Instanzen (A) beschleunigen zwar die CPU, aber Netzwerk-Downloads und APT-Installs dauern trotzdem Minuten. In der SAA-C03 Prüfung ist 'Golden AMI via EC2 Image Builder' immer die Musterlösung für langsame User-Data-Skripte.

---

### Frage 7: [Compute & High Availability]
**Szenario:** Ein Entwicklerteam möchte Microservices auf AWS bereitstellen. Einige Services laufen nur für 200 Millisekunden, wenn ein Tor fällt, und verarbeiten Ereignisse. Andere Services sind langlebige Hintergrundprozesse, die kontinuierlich Quoten berechnen. Welche Kombination aus AWS-Services ist am kostengünstigsten und architektonisch saubersten?

- **(A)** AWS Lambda für die kurzlebigen Tor-Ereignisse; Amazon ECS mit Fargate für die langlebigen Hintergrundprozesse.
- **(B)** AWS Lambda für beide Workloads, wobei die langlebigen Prozesse alle 15 Minuten rekursiv neu gestartet werden.
- **(C)** Amazon EC2 On-Demand für beide Workloads auf einer gemeinsamen großen Instanz.
- **(D)** AWS Step Functions ohne Compute-Ressourcen.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Lambda ist optimal für ereignisgesteuerte, sub-sekündliche Spitzenlasten (Abrechnung nach Millisekunden). Langlebige Prozesse (>15 Minuten) können nicht auf Lambda laufen (15-Minuten-Timeout) und gehören auf ECS Fargate oder EC2.

⚠️ **Prüfungsfalle:**
Falle: Lambda hat ein hartes Timeout von 15 Minuten. Workarounds mit rekursivem Neustart (B) sind fehleranfällig, verletzen Best Practices und werden in der Prüfung als falsch bewertet.

---

### Frage 8: [Compute & High Availability]
**Szenario:** Ein Solutions Architect muss sicherstellen, dass EC2-Instanzen in einer Auto Scaling Gruppe gleichmäßig über 3 Verfügbarkeitszonen verteilt bleiben. Wenn eine Instanz in AZ-a ungesund wird, was unternimmt die ASG standardmäßig?

- **(A)** Sie wartet 24 Stunden, bevor sie die Instanz neu startet.
- **(B)** Sie beendet die ungesunde Instanz und startet eine neue Instanz in derselben Availability Zone (AZ-a), um die Zonen-Balance zu wahren.
- **(C)** Sie verschiebt die Festplatte (EBS-Volume) sofort in eine andere Zone.
- **(D)** Sie alarmiert den Systemadministrator via SNS, führt aber keine automatischen Aktionen aus.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Die ASG strebt immer ein ausgewogenes Gleichgewicht über alle konfigurierten AZs an. Fällt eine Instanz in AZ-a aus, terminiert die ASG diese und launcht den Ersatz in derselben AZ-a.

⚠️ **Prüfungsfalle:**
Falle: EBS-Volumes sind an eine spezifische AZ gebunden und können nicht einfach 'on-the-fly' in eine andere AZ verschoben werden (C).

---

### Frage 9: [Compute & High Availability]
**Szenario:** Welche Health-Check-Konfiguration sollte am Application Load Balancer für die Wett-API gewählt werden, um zu verhindern, dass Anfragen an Instanzen gesendet werden, deren interne Datenbank-Verbindung blockiert ist?

- **(A)** Ein simpler TCP-Ping auf Port 80.
- **(B)** Ein HTTP-Health-Check auf einen dedizierten Deep-Health-Endpoint (z. B. '/health/deep'), der Datenbank- und Cache-Verbindungen prüft und HTTP 200 zurückgibt.
- **(C)** Deaktivierung der Health Checks zur Schonung der Systemressourcen.
- **(D)** Ein CloudWatch CPU-Alarm, der den ALB steuert.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Ein dedizierter Deep-Health-Check-Pfad testet, ob die Anwendung nicht nur HTTP-Pakete annimmt, sondern ob interne Abhängigkeiten (Datenbank, Cache) funktionsfähig sind. Nur bei Erfolg meldet er HTTP 200.

⚠️ **Prüfungsfalle:**
Falle: Ein TCP-Ping (A) meldet 'healthy', selbst wenn der Webserver einen internen 500 Internal Server Error wirft, da der TCP-Port offen ist.

---

### Frage 10: [Compute & High Availability]
**Szenario:** Eine Wettanwendung speichert Session-Zustände lokal im Arbeitsspeicher der EC2-Instanzen. Nutzer beschweren sich, dass sie beim Aktualisieren der Seite plötzlich abgemeldet werden. Wie sollte die Architektur modernisiert werden, um dem Well-Architected Framework zu entsprechen?

- **(A)** Sticky Sessions (Session Affinity) auf dem ALB dauerhaft aktivieren.
- **(B)** Die Anwendung zustandslos (stateless) gestalten und Session-Daten in Amazon ElastiCache for Redis oder DynamoDB auslagern.
- **(C)** Die Auto-Scaling-Gruppe auf maximal 1 Instanz begrenzen.
- **(D)** EBS Multi-Attach verwenden, um den Speicher aller Instanzen zu koppeln.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Das Well-Architected Framework fordert 'Stateless Compute Layers'. Session-Zustände gehören in einen schnellen, zentralen Shared Cache (ElastiCache Redis) oder eine NoSQL-Datenbank (DynamoDB). Dadurch kann jede EC2-Instanz jeden Request bedienen.

⚠️ **Prüfungsfalle:**
Falle: Sticky Sessions (A) lösen das Problem zwar kurzfristig, verhindern aber echte Lastverteilung und brechen zusammen, wenn eine Instanz skaliert oder abstürzt. In der SAA-C03 Prüfung ist Stateless + Distributed Cache immer die überlegene Architekten-Lösung.

---

### Frage 11: [Decoupling & Messaging]
**Szenario:** Bei der Platzierung von Live-Wetten muss sichergestellt werden, dass Wetten strikt in der Reihenfolge ihres Eingangs verarbeitet werden und keine Wette doppelt verbucht wird. Welche Messaging-Lösung erfüllt diese Anforderungen?

- **(A)** Amazon SQS Standard Queue
- **(B)** Amazon SQS FIFO Queue mit MessageDeduplicationId und MessageGroupId
- **(C)** Amazon SNS Topic mit SMS-Abonnenten
- **(D)** Amazon Simple Email Service (SES)

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Amazon SQS FIFO garantiert First-In-First-Out-Zustellung und Exactly-Once-Processing. Über die MessageGroupId wird die Reihenfolge für Gruppen (z. B. pro Benutzer oder Spiel) garantiert; die MessageDeduplicationId verhindert doppelte Nachrichten.

⚠️ **Prüfungsfalle:**
Falle: SQS Standard (A) bietet nur 'Best-effort ordering' (Reihenfolge kann variieren) und 'At-least-once delivery' (Duplikate sind möglich).

---

### Frage 12: [Decoupling & Messaging]
**Szenario:** Ein Worker-Prozess stürzt regelmäßig ab, wenn er fehlerhafte Wett-Payloads verarbeitet. Dadurch verbleibt die Nachricht in der SQS-Queue und blockiert nach Ablauf des Visibility Timeouts wiederholt andere Worker. Wie kann der Architect diesen 'Poison Pill'-Effekt verhindern?

- **(A)** Den Visibility Timeout auf 0 Sekunden setzen.
- **(B)** Eine Dead-Letter Queue (DLQ) mit einer maxReceiveCount-Bedingung konfigurieren.
- **(C)** Die gesamte SQS Queue nach jedem Absturz löschen und neu anlegen.
- **(D)** Die maximale Nachrichtengröße auf 1 KB reduzieren.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Eine Dead-Letter Queue (DLQ) fängt Nachrichten ab, die nach einer bestimmten Anzahl von Versuchen (maxReceiveCount, z.B. 3 oder 5) nicht erfolgreich verarbeitet wurden. Dadurch wird die Hauptqueue nicht blockiert und Entwickler können die fehlerhaften Nachrichten isoliert analysieren.

⚠️ **Prüfungsfalle:**
Falle: Den Visibility Timeout auf 0 zu setzen (A) verschlimmert das Problem sofort, da die fehlerhafte Nachricht ohne Pause im Dauerloop verarbeitet wird.

---

### Frage 13: [Decoupling & Messaging]
**Szenario:** Wenn ein Tor bestätigt wird, müssen drei verschiedene Systeme zeitgleich benachrichtigt werden: die Quoten-Engine, das Push-Benachrichtigungssystem für Mobile-Apps und das Betrugserkennungssystem. Welche Architektur setzt das Fan-Out-Pattern am effizientesten um?

- **(A)** Der API-Server sendet sequenziell drei separate HTTP-Requests an jedes System.
- **(B)** Veröffentlichung des Ereignisses auf einem Amazon SNS Topic, das drei separate Amazon SQS Queues als Abonnenten hat (SNS Fan-Out zu SQS).
- **(C)** Speichern des Tors in einer Textdatei auf einem S3-Bucket und stündliches Polling.
- **(D)** Nutzung einer einzelnen SQS-Standard-Queue, aus der alle drei Systeme gleichzeitig lesen.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Das klassische SNS-to-SQS Fan-Out-Muster publiziert eine Nachricht einmal an ein SNS Topic. Mehrere SQS-Queues abonnieren dieses Topic. Jedes Teilsystem erhält eine eigene Queue und kann die Nachricht im eigenen Tempo unabhängig verarbeiten.

⚠️ **Prüfungsfalle:**
Falle: Wenn mehrere Systeme aus einer einzelnen SQS-Queue lesen (D), stiehlt ein System dem anderen die Nachricht weg, da eine SQS-Nachricht standardmäßig nur von einem Konsumenten verarbeitet wird!

---

### Frage 14: [Decoupling & Messaging]
**Szenario:** Ein Buchmacher sendet kontinuierlich Millionen von Live-Quoten-Updates pro Sekunde. Mehrere Analyse-Anwendungen müssen denselben Datenstrom in Echtzeit und mit Möglichkeit zur historischen Wiederholung (Replay bis zu 7 Tage) konsumieren. Welcher Service ist die beste Wahl?

- **(A)** Amazon SQS Standard Queue
- **(B)** Amazon Kinesis Data Streams
- **(C)** Amazon SNS
- **(D)** AWS Step Functions

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Amazon Kinesis Data Streams ist für massive Streaming-Daten mit mehreren parallelen Readern (Multi-Consumer) und konfigurierbarer Datenaufbewahrung (Retention bis zu 365 Tage, standardmäßig 24h bis 7 Tage) konzipiert. Konsumenten können Datenströme erneut abspielen (Replay).

⚠️ **Prüfungsfalle:**
Falle: SQS (A) löscht Nachrichten nach dem Konsumieren; Replay ist unmöglich. SNS (C) speichert Nachrichten nicht ab (kein Puffer / kein Replay).

---

### Frage 15: [Decoupling & Messaging]
**Szenario:** Ein Worker benötigt typischerweise 45 Sekunden, um eine komplexe Wette zu validieren und abzurechnen. Der Standard Visibility Timeout der SQS Queue beträgt jedoch 30 Sekunden. Was geschieht in diesem System?

- **(A)** Die Nachricht wird nach 30 Sekunden automatisch gelöscht.
- **(B)** Die Nachricht wird nach 30 Sekunden wieder für andere Worker sichtbar und wird fälschlicherweise ein zweites Mal parallel verarbeitet.
- **(C)** Der Worker stürzt mit einem Timeout-Fehler ab.
- **(D)** SQS erhöht den Timeout automatisch auf 10 Minuten.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Wenn der Visibility Timeout abläuft, bevor der Worker die Nachricht löscht, nimmt SQS an, der Worker sei abgestürzt, und stellt die Nachricht wieder in die Queue. Ein anderer Worker schnappt sich dieselbe Nachricht -> Doppelverarbeitung!

⚠️ **Prüfungsfalle:**
Falle: SQS verlängert Timeouts nicht automatisch (D). Die Lösung im Code lautet: Entweder den Visibility Timeout der Queue auf 60–90 Sekunden setzen oder den API-Aufruf `ChangeMessageVisibility` nutzen.

---

### Frage 16: [Decoupling & Messaging]
**Szenario:** Um Kosten für Amazon SQS Abfragen zu minimieren und leere Antworten zu vermeiden, welche Konfiguration sollte das Entwicklerteam aktivieren?

- **(A)** Short Polling mit WaitTimeSeconds = 0
- **(B)** Long Polling mit WaitTimeSeconds = 20
- **(C)** BatchSize = 1 und ständiges Dauerabfragen
- **(D)** Dead-Letter Queue mit 1 Sekunde Verzögerung

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Long Polling (WaitTimeSeconds bis zu 20) lässt den Receive-Aufruf warten, bis mindestens eine Nachricht verfügbar ist. Das reduziert leere Antworten (Empty Receives) drastisch und spart signifikant API-Kosten.

⚠️ **Prüfungsfalle:**
Falle: Short Polling (A) antwortet sofort, auch wenn keine Nachrichten da sind, was zu Millionen unnötigen, kostenpflichtigen API-Aufrufen führt.

---

### Frage 17: [Decoupling & Messaging]
**Szenario:** Ein Solutions Architect möchte Microservices über asynchrone Ereignisse koppeln. Das System muss Ereignisse basierend auf flexiblen JSON-Attributen filtern und direkt an über 20 verschiedene AWS- und SaaS-Ziele (wie Datadog, PagerDuty, Lambda) weiterleiten. Welcher Service bietet die modernste native Integration?

- **(A)** Amazon SQS
- **(B)** Amazon EventBridge (früher CloudWatch Events)
- **(C)** Amazon SES
- **(D)** AWS AppSync

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Amazon EventBridge ist der serverlose Event-Bus von AWS. Er bietet inhaltsbasierte Ereignisfilterung (Content-based filtering) und native Integrationen mit AWS-Services sowie Drittanbieter-SaaS-Plattformen.

⚠️ **Prüfungsfalle:**
Falle: SQS (A) ist eine simple Punkt-zu-Punkt-Warteschlange ohne intelligentes Event-Routing oder SaaS-Integrationen.

---

### Frage 18: [Decoupling & Messaging]
**Szenario:** Eine Wett-Transaktion erfordert die Ausführung von vier Schritten: 1. Guthaben prüfen, 2. Wette reservieren, 3. Kreditkarte belasten, 4. Quittung versenden. Schlägt Schritt 3 fehl, müssen Schritt 2 und 1 kompensiert (rückgängig gemacht) werden (Saga-Pattern). Welcher AWS-Service orchestriert diesen Ablauf am besten?

- **(A)** AWS Step Functions mit State Machine
- **(B)** Amazon Kinesis Data Firehose
- **(C)** Amazon EC2 Cron-Job
- **(D)** AWS Elastic Beanstalk Worker Environment

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
AWS Step Functions ist der De-facto-Standard zur Orchestrierung verteilter Microservice-Transaktionen und Workflows (Saga Pattern) mit integriertem Error Handling, Retry-Logik und Catch/Compensating Branches.

⚠️ **Prüfungsfalle:**
Falle: Firehose (B) ist ein Streaming-ETL-Tool zum Laden von Daten in S3/Redshift und kann keine Geschäftslogik oder Transaktionen orchestrieren.

---

### Frage 19: [Decoupling & Messaging]
**Szenario:** Ein Kinesis Data Stream verzeichnet den Fehler 'WriteProvisionedThroughputExceeded'. Was ist die schnellste und architektonisch sauberste Maßnahme, um den Durchsatz sofort zu erhöhen?

- **(A)** Den Kinesis Stream löschen und durch SQS Standard ersetzen.
- **(B)** Die Anzahl der Shards im Kinesis Stream erhöhen (Resharding) oder den Stream auf den 'On-Demand Capacity Mode' umstellen.
- **(C)** Die Datensätze vor dem Senden unkomprimiert lassen.
- **(D)** Den Retention-Zeitraum von 24 Stunden auf 7 Tage verlängern.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Jeder Shard in Kinesis liefert 1 MB/s bzw. 1.000 Records/s Write-Kapazität. Überschreitet der Traffic diese Grenze, tritt ThroughputExceeded auf. Erhöhung der Shard-Zahl oder die Aktivierung des On-Demand Modes löst den Engpass sofort.

⚠️ **Prüfungsfalle:**
Falle: Eine Verlängerung der Retention (D) ändert nur die Speicherdauer, nicht aber die Schreibrate (Durchsatz).

---

### Frage 20: [Decoupling & Messaging]
**Szenario:** Eine Wett-Applikation muss sicherstellen, dass bei der Übertragung sensibler Kreditkartendaten und Wetteinsätze über Amazon SQS die Daten im Ruhezustand (at rest) verschlüsselt sind. Welche Lösung erfüllt Compliance-Vorgaben bei geringstem Administrationsaufwand?

- **(A)** Serverseitige Verschlüsselung (SSE) auf der SQS Queue mit AWS KMS (SSE-SQS oder SSE-KMS) aktivieren.
- **(B)** Die Nachrichten vor dem Absenden manuell mit einem PGP-Schlüssel auf dem Webserver verschlüsseln.
- **(C)** Ein SSL/TLS-Zertifikat auf dem EC2-Worker installieren.
- **(D)** SQS in einem privaten VPC-Subnetz ohne Internet-Gateway betreiben.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
SQS bietet native serverseitige Verschlüsselung mit AWS KMS (SSE-KMS oder SSE-SQS). Ein Klick bzw. ein CloudFormation-Attribut genügt, um alle Nachrichten transparent im Ruhezustand zu verschlüsseln.

⚠️ **Prüfungsfalle:**
Falle: Manuelle Client-seitige PGP-Verschlüsselung (B) bedeutet massiven Entwicklungs- und Schlüsselverwaltungsaufwand und widerspricht dem Grundsatz 'least operational overhead'.

---

### Frage 21: [Databases & In-Memory Caching]
**Szenario:** Die Wettquoten für Live-Spiele werden millionenfach pro Minute abgefragt. Die Quoten ändern sich ständig, erfordern Latenzen unter 1 Millisekunde und komplexe Datenstrukturen wie geordnete Sets (Sorted Sets für Live-Ranglisten). Welcher In-Memory-Cache ist ideal?

- **(A)** Amazon ElastiCache for Memcached
- **(B)** Amazon ElastiCache for Redis
- **(C)** Amazon RDS for PostgreSQL
- **(D)** AWS Storage Gateway

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
ElastiCache for Redis unterstützt fortgeschrittene Datenstrukturen (Sorted Sets, Hashes, Lists, Bitmaps), bietet Multi-AZ-Replikation mit automatischem Failover und liefert Sub-Millisekunden-Latenz.

⚠️ **Prüfungsfalle:**
Falle: Memcached (A) ist ein reiner einfacher Key-Value-Store ohne Unterstützung komplexer Datenstrukturen, ohne Persistenz und ohne automatisches Multi-AZ Failover.

---

### Frage 22: [Databases & In-Memory Caching]
**Szenario:** Ein Solutions Architect entwirft die Datenbank für Benutzerguthaben. Wenn ein Nutzer eine Wette platziert, muss das Guthaben in Tabelle A verringert und zeitgleich der Wettschein in Tabelle B angelegt werden. Entweder beides gelingt oder beides schlägt fehl. Welche Amazon DynamoDB Funktion garantiert dieses atomare Verhalten?

- **(A)** DynamoDB BatchWriteItem
- **(B)** DynamoDB TransactWriteItems
- **(C)** DynamoDB Global Secondary Indexes
- **(D)** DynamoDB ConsistentRead = True

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
DynamoDB Transactions (`TransactWriteItems`) bietet vollumfängliche ACID-Garantie (Atomicity, Consistency, Isolation, Durability) über mehrere Items und Tabellen hinweg. Schlägt eine Operation fehl, wird die gesamte Transaktion rückgängig gemacht.

⚠️ **Prüfungsfalle:**
Falle: `BatchWriteItem` (A) führt Operationen parallel aus, ist aber NICHT transaktional! Wenn ein Item fehlschlägt, können andere trotzdem geschrieben werden (Teilerfolg/Inkonsistenz).

---

### Frage 23: [Databases & In-Memory Caching]
**Szenario:** Die relationale Reporting-Datenbank auf Amazon Aurora MySQL erfährt während Spielabenden eine extreme Last durch reine SELECT-Leseabfragen der Analysten, wodurch die Hauptdatenbank verlangsamt wird. Wie kann die Lese-Performance sofort skaliert werden?

- **(A)** Eine Multi-AZ-Bereitstellung aktivieren.
- **(B)** Bis zu 15 Aurora Read Replicas hinzufügen und den Aurora Reader Endpoint in der Reporting-Software hinterlegen.
- **(C)** Die Primär-Instanz täglich manuell auf db.r6g.16xlarge skalieren.
- **(D)** Den Aurora Storage von EBS gp2 auf io2 umstellen.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Aurora erlaubt bis zu 15 Read Replicas mit minimalem Replikations-Lag (<10ms). Über den automatischen 'Reader Endpoint' wird der Leseverkehr per Load Balancing gleichmäßig über alle Replicas verteilt, wodurch die Writer-Instanz entlastet wird.

⚠️ **Prüfungsfalle:**
Falle: Multi-AZ (A) dient primär der Hochverfügbarkeit (Disaster Recovery). Bei Standard RDS ist die Standby-Instanz nicht einmal lesbar! Nur Read Replicas skalieren die Lese-Performance.

---

### Frage 24: [Databases & In-Memory Caching]
**Szenario:** Eine DynamoDB-Tabelle für Benutzerprofile erlebt plötzliche Lesespitzen bei populären Spielen. Das Team möchte die Lese-Latenz von wenigen Millisekunden auf Mikrosekunden senken, ohne den Anwendungscode umfangreich umzuschreiben. Welcher Service löst das?

- **(A)** Amazon DynamoDB Accelerator (DAX)
- **(B)** Amazon CloudFront mit S3 Origin
- **(C)** Amazon Redshift Spectrum
- **(D)** Amazon EFS mit General Purpose Mode

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
DynamoDB Accelerator (DAX) ist ein vollständig verwalteter, hochverfügbarer In-Memory-Cache speziell für DynamoDB. Er reduziert Latenzen von Millisekunden auf Mikrosekunden und ist API-kompatibel (keine Code-Änderung an Abfragen nötig).

⚠️ **Prüfungsfalle:**
Falle: CloudFront (B) cacht HTTP-Webinhalte, aber keine internen NoSQL-Datenbankabfragen.

---

### Frage 25: [Databases & In-Memory Caching]
**Szenario:** Ein Buchmacher muss Finanzdaten für behördliche Audits in einer PostgreSQL-Datenbank speichern. Das System muss bei einem Hardwareausfall der Primärinstanz innerhalb von 60 Sekunden ohne Datenverlust automatisch auf eine Standby-Instanz umschalten. Welche Konfiguration ist zwingend erforderlich?

- **(A)** Ein täglicher automatisiertes Backup-Fenster.
- **(B)** Aktivierung von Amazon RDS Multi-AZ Deployment.
- **(C)** Ein Read Replica in einer anderen AWS-Region.
- **(D)** Manuelle DNS-Aktualisierung über Route 53.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
RDS Multi-AZ repliziert Daten synchron in eine Standby-Instanz in einer zweiten AZ. Bei einem Ausfall schaltet RDS automatisch (DNS Failover) in typischerweise 60–120 Sekunden ohne Datenverlust auf die Standby-Instanz um.

⚠️ **Prüfungsfalle:**
Falle: Read Replicas (C) nutzen asynchrone Replikation; bei manuellem Failover kann es zu Datenverlust (Data Lag) kommen. Nur Multi-AZ bietet synchrones Failover.

---

### Frage 26: [Databases & In-Memory Caching]
**Szenario:** Die Wettplattform hat unvorhersehbare Lastmuster: Manchmal 10 Stunden fast kein Traffic, dann plötzlich gigantische Lastspitzen. Das Team möchte eine relationale PostgreSQL-kompatible Datenbank nutzen, die Kapazitäten automatisch nach oben und unten anpasst und bei Inaktivität Kosten spart. Welche Datenbank ist optimal?

- **(A)** Amazon RDS for PostgreSQL Single-AZ mit Reserved Instances
- **(B)** Amazon Aurora Serverless v2
- **(C)** Amazon DynamoDB im Provisioned Mode
- **(D)** Self-hosted PostgreSQL auf Amazon EC2

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Amazon Aurora Serverless v2 skaliert Rechen- und Speicherkapazitäten (in ACUs - Aurora Capacity Units) in Sekundenbruchteilen feingranular nach oben oder unten, perfekt für dynamische und unberechenbare Lastspitzen.

⚠️ **Prüfungsfalle:**
Falle: Reserved Instances (A) bezahlen für feste 24/7 Kapazität, was bei stark schwankender Last Geld verschwendet. DynamoDB (C) ist NoSQL, nicht relational/PostgreSQL.

---

### Frage 27: [Databases & In-Memory Caching]
**Szenario:** Jedes Mal, wenn ein neuer Wettschein in DynamoDB eingefügt wird, muss in Echtzeit eine Betrugsprüfung durch eine serverlose Funktion erfolgen. Welches Feature stellt die Änderungshistorie von DynamoDB-Einträgen als Event-Stream bereit?

- **(A)** DynamoDB Auto Scaling
- **(B)** Amazon DynamoDB Streams gekoppelt mit AWS Lambda
- **(C)** Amazon S3 Versioning
- **(D)** AWS CloudTrail Event History

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
DynamoDB Streams erfasst eine zeitlich geordnete Abfolge aller Änderungen (INSERT, MODIFY, REMOVE) auf Elementebene und kann direkt eine AWS Lambda-Funktion triggern (Event-driven Architecture).

⚠️ **Prüfungsfalle:**
Falle: CloudTrail (D) erfasst Management-API-Aufrufe (wer hat die Tabelle gelöscht?), nicht aber operative Datensatz-Änderungen in der Tabelle selbst.

---

### Frage 28: [Databases & In-Memory Caching]
**Szenario:** Eine Wett-Applikation muss Wettquoten global für Nutzer in Europa und Asien mit Lese- und Schreibzugriffen unter 10 Millisekunden bereitstellen. Schreibzugriffe in Frankfurt müssen sofort in Singapur sichtbar sein. Welche Datenbanklösung erfüllt diese globale Anforderung?

- **(A)** Amazon RDS Multi-AZ
- **(B)** Amazon DynamoDB Global Tables
- **(C)** Amazon S3 mit Cross-Region Replication
- **(D)** Amazon Redshift Multi-Cluster

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
DynamoDB Global Tables bietet voll verwaltete, multi-regionale Active-Active-Replikation mit Fast Local Read/Write Latency weltweit.

⚠️ **Prüfungsfalle:**
Falle: RDS Multi-AZ (A) existiert nur innerhalb EINER einzigen Region (über mehrere AZs). Es ist keine globale Multi-Region-Lösung.

---

### Frage 29: [Databases & In-Memory Caching]
**Szenario:** Ein Datenbankadministrator stellt fest, dass Amazon RDS for MySQL unter hoher Schreiblast leidet, weil die Festplatten-IOPS erschöpft sind. Der Speicher ist aktuell auf 100 GB General Purpose SSD (gp2) konfiguriert. Was ist die effektivste Maßnahme zur Steigerung der I/O-Performance?

- **(A)** Auf Provisioned IOPS SSD (io1 oder io2) oder General Purpose (gp3) mit dediziert zugewiesenen IOPS umstellen.
- **(B)** Die Datenbank auf Magnetic Storage (Standard) downgraden.
- **(C)** Ein Read Replica hinzufügen.
- **(D)** Den Port der Datenbank von 3306 auf 80 umstellen.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
gp2 bindet IOPS an die Volumegröße (3 IOPS pro GB). Durch Umstellung auf gp3 oder io2 können IOPS und Durchsatz unabhängig von der Speichergröße hochskaliert werden, um extreme Schreiblasten abzufedern.

⚠️ **Prüfungsfalle:**
Falle: Read Replicas (C) helfen nur bei Leselast (SELECTs), nicht bei Schreibengpässen (INSERTs/UPDATEs) auf der Primär-Instanz.

---

### Frage 30: [Databases & In-Memory Caching]
**Szenario:** Ein Entwicklerteam benötigt für eine temporäre Marketing-Aktion einen simplen In-Memory-Objekt-Cache, um HTML-Fragmente zu cachen. Es sind keine Replikation, keine Snapshots und keine komplexen Datentypen erforderlich. Das Budget ist minimal. Welcher Service passt am besten?

- **(A)** Amazon ElastiCache for Memcached
- **(B)** Amazon Aurora Multi-Master
- **(C)** Amazon Neptune Graph Database
- **(D)** AWS Snowball Edge

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
ElastiCache for Memcached ist ein reiner, hochgradig multithreaded Key-Value Cache. Für einfache Objekt-Caches ohne Bedarf an Replikation oder Persistenz ist Memcached einfacher und kosteneffizienter als Redis.

⚠️ **Prüfungsfalle:**
Falle: Wenn die Prüfungsfrage nach 'Cluster Mode', 'Pub/Sub', 'Sorted Sets' oder 'High Availability Failover' fragt -> Redis. Fragt sie nach 'simple key-value object cache, multi-threaded' -> Memcached.

---

### Frage 31: [API Gateway & Serverless]
**Szenario:** Eine mobile Sportwetten-App muss Live-Spielstände und Quoten im Sekundentakt an Hunderttausende Clients pushen, ohne dass Clients alle 2 Sekunden neue HTTP-Requests senden müssen. Welcher Service unterstützt bidirektionale Echtzeitkommunikation nativ?

- **(A)** Amazon API Gateway mit WebSocket APIs
- **(B)** Amazon API Gateway mit REST APIs
- **(C)** Application Load Balancer mit HTTP/1.0
- **(D)** AWS Simple Notification Service via E-Mail

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
API Gateway WebSocket APIs halten persistente Verbindungen zwischen Client und Server aufrecht und ermöglichen echten Server-Push in Echtzeit mit minimalem Netzwerk-Overhead.

⚠️ **Prüfungsfalle:**
Falle: Standard REST APIs (B) unterstützen nur Request-Response-Modelle; Clients müssten ständiges Long-Polling betreiben, was Server und Netzwerk überlastet.

---

### Frage 32: [API Gateway & Serverless]
**Szenario:** Um die Backend-Systeme vor Denial-of-Service-Angriffen und unkontrollierten Lastspitzen zu schützen, möchte der Architect die Anzahl der Anfragen pro Sekunde pro API-Key auf 500 Requests/s begrenzen. Welches Feature von API Gateway bietet dies?

- **(A)** Usage Plans und Throttling (Rate Limits & Burst Limits)
- **(B)** AWS Shield Advanced ohne Konfiguration
- **(C)** Amazon Route 53 Geolocation Routing
- **(D)** AWS Direct Connect

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
API Gateway Usage Plans ermöglichen die Definition von Throttling-Grenzwerten (Rate und Burst) auf API-Key- oder Methodenebene. Überschreitet ein Client das Limit, erhält er den HTTP Status Code 429 (Too Many Requests).

⚠️ **Prüfungsfalle:**
Falle: AWS Shield (B) schützt vor Layer-3/4-DDoS-Angriffen, kann aber keine anwendungsspezifischen API-Key-Kontingente auf Anwendungsebene verwalten.

---

### Frage 33: [API Gateway & Serverless]
**Szenario:** Eine AWS Lambda Funktion zur Quotenberechnung benötigt bei Kaltstarts (Cold Starts) 4 Sekunden zur Initialisierung von Machine-Learning-Bibliotheken. Während eines Live-Spiels ist diese Latenz inakzeptabel. Wie kann der Architect Kaltstarts komplett eliminieren?

- **(A)** Provisioned Concurrency für die Lambda-Funktion konfigurieren.
- **(B)** Den Speicher der Lambda-Funktion auf 128 MB reduzieren.
- **(C)** Die Lambda-Funktion in ein öffentliches Subnetz ohne NAT Gateway verschieben.
- **(D)** Die Funktion durch ein EC2-Bash-Skript ersetzen.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Provisioned Concurrency hält eine definierte Anzahl von Ausführungsumgebungen initialisiert und dauerhaft bereit. Eingehende Anfragen werden sofort im zweistelligen Millisekundenbereich bedient – Kaltstarts entfallen komplett.

⚠️ **Prüfungsfalle:**
Falle: Den Speicher auf 128 MB zu reduzieren (B) macht die Funktion noch langsamer, da Lambda CPU-Leistung proportional zum Speicher zuweist.

---

### Frage 34: [API Gateway & Serverless]
**Szenario:** Eine Lambda-Funktion greift auf sensible Zugangsdaten für externe Buchmacher-APIs zu. Wo sollten diese Zugangsdaten gespeichert und automatisch rotiert werden?

- **(A)** Fest im Quellcode der Lambda-Funktion als Konstante (Hardcoded).
- **(B)** In einer öffentlichen Datei auf Amazon S3.
- **(C)** In AWS Secrets Manager mit aktivierter automatischer Rotation via Lambda.
- **(D)** Im Betriebssystem-Root-Verzeichnis der EC2-Instanz.

**Richtige Antwort: (C)**

💡 **Die Architekten-Erklärung:**
AWS Secrets Manager speichert Datenbank-Passwörter, API-Keys und OAuth-Tokens sicher verschlüsselt mit AWS KMS und unterstützt automatisierte Rotation von Secrets ohne Downtime.

⚠️ **Prüfungsfalle:**
Falle: AWS Systems Manager Parameter Store speichert zwar auch Strings, bietet aber keine native, vollautomatisierte Secrets-Rotation out-of-the-box wie Secrets Manager.

---

### Frage 35: [API Gateway & Serverless]
**Szenario:** Wie kann ein Solutions Architect verhindern, dass eine Lambda-Funktion, die unkontrolliert skaliert, den Connection Pool einer nachgelagerten relationalen RDS-Datenbank lahmlegt?

- **(A)** Amazon RDS Proxy zwischen Lambda und der RDS-Datenbank implementieren und Reserved Concurrency auf der Lambda-Funktion einrichten.
- **(B)** Den RDS Instance-Typ auf t2.micro verkleinern.
- **(C)** Die Lambda-Funktion ohne Timeout-Begrenzung laufen lassen.
- **(D)** Die Datenbank-Verbindung in jedem Lambda-Aufruf neu aufbauen und nie schließen.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Amazon RDS Proxy verwaltet einen geteilten Pool von Datenbank-Verbindungen und fängt Tausende gleichzeitige Lambda-Aufrufe ab. 'Reserved Concurrency' deckelt zusätzlich die maximale Anzahl paralleler Lambda-Instanzen.

⚠️ **Prüfungsfalle:**
Falle: In Lambda Verbindungen bei jedem Aufruf neu zu öffnen (D), führt binnen Sekunden zum gefürchteten Fehler 'Too Many Connections'.

---

### Frage 36: [API Gateway & Serverless]
**Szenario:** Ein API Gateway soll Anfragen für statische Quoten-Listen (die sich nur alle 30 Sekunden ändern) nicht jedes Mal an das Backend weiterleiten. Welche Lösung ist am kostengünstigsten und performantesten?

- **(A)** API Gateway Stage Caching mit einer TTL von 30 Sekunden aktivieren.
- **(B)** Eine EC2-Instanz vor das API Gateway schalten.
- **(C)** Die Anfragen in eine SQS Queue umleiten.
- **(D)** AWS Glue Crawler im 30-Sekunden-Takt ausführen.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
API Gateway bietet integriertes Stage Caching. Antworten werden für die definierte Time-to-Live (TTL, z.B. 30 Sekunden) zwischengespeichert. Nachfolgende Anfragen werden direkt aus dem Cache beantwortet.

⚠️ **Prüfungsfalle:**
Falle: SQS (C) dient der Entkopplung von Schreibvorgängen, nicht dem Cachen von Leseabfragen.

---

### Frage 37: [API Gateway & Serverless]
**Szenario:** Eine Microservices-Architektur nutzt AWS Lambda. Das Entwicklerteam möchte die Ausführungszeiten, Latenzen und Engpässe über mehrere Microservices und AWS-Dienste hinweg lückenlos visualisieren und analysieren. Welches Tool ist dafür gedacht?

- **(A)** AWS X-Ray
- **(B)** AWS Trusted Advisor
- **(C)** AWS Budgets
- **(D)** Amazon Macie

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
AWS X-Ray bietet verteiltes Tracing (Distributed Tracing). Es erstellt Service-Maps, visualisiert Latenzen über Servicegrenzen hinweg und deckt Bottlenecks in verteilten Architekturen auf.

⚠️ **Prüfungsfalle:**
Falle: Trusted Advisor (B) gibt Empfehlungen zu Kosten, Sicherheit und Limits, trace-t aber keine Anwendungsanfragen. Macie (D) scannt S3 auf sensible personenbezogene Daten (PII).

---

### Frage 38: [API Gateway & Serverless]
**Szenario:** Welche Integrationsart in API Gateway ermöglicht es, Daten direkt ohne Zwischenschaltung einer Lambda-Funktion in eine Amazon SQS Queue oder DynamoDB-Tabelle zu schreiben?

- **(A)** AWS Service Integration (HTTP/Action)
- **(B)** Mock Integration
- **(C)** VPC Link zu einer On-Premises Firewall
- **(D)** Lambda Authorizer

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
API Gateway unterstützt direkte 'AWS Service Integrations'. Damit kann ein REST-Endpunkt ohne eine einzige Zeile Lambda-Code direkt Aktionen auf SQS (`SendMessage`) oder DynamoDB (`PutItem`) ausführen. Das spart Kosten und Latenz.

⚠️ **Prüfungsfalle:**
Falle: Mock Integration (B) liefert statische Testantworten ohne Backend-Verbindung. Lambda Authorizer (D) dient nur der Authentifizierung/Autorisierung mit JWT.

---

### Frage 39: [API Gateway & Serverless]
**Szenario:** Eine Lambda-Funktion in einer VPC muss auf Daten in Amazon S3 zugreifen, ohne dass der Datenverkehr das öffentliche Internet durchquert oder Kosten für ein NAT Gateway anfallen. Was sollte eingerichtet werden?

- **(A)** Ein VPC Gateway Endpoint für Amazon S3.
- **(B)** Ein Internet Gateway mit Route 0.0.0.0/0.
- **(C)** Eine AWS Direct Connect Standleitung.
- **(D)** Ein Software-VPN auf einer EC2-Instanz.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
VPC Gateway Endpoints für Amazon S3 (und DynamoDB) sind kostenlos und leiten Traffic direkt über das private AWS-Backbone-Netzwerk an S3 weiter, ohne NAT Gateway oder Internet-Verbindung.

⚠️ **Prüfungsfalle:**
Falle: NAT Gateways kosten stündliche Grundgebühren plus Datenverarbeitungsgebühren. In der Prüfung ist für S3 und DynamoDB immer der kostenlose 'Gateway Endpoint' die Musterantwort!

---

### Frage 40: [API Gateway & Serverless]
**Szenario:** Ein Buchmacher-Startup möchte die API-Kosten drastisch senken. Die Anwendung benötigt einfache HTTP-Endpunkte mit JWT-Validierung und Anbindung an Lambda, benötigt aber keine fortgeschrittenen Funktionen wie WebSockets, API-Caching oder SOAP-Transformationen. Welcher API-Typ sollte gewählt werden?

- **(A)** HTTP APIs (Amazon API Gateway)
- **(B)** REST APIs (Amazon API Gateway)
- **(C)** Classic Load Balancer
- **(D)** Amazon SimpleDB

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
HTTP APIs sind bis zu 71% günstiger als REST APIs und bieten bis zu 60% geringere Latenz. Sie sind optimiert für moderne Serverless-Workloads mit nativer OpenID/OAuth/JWT-Autorisierung.

⚠️ **Prüfungsfalle:**
Falle: REST APIs (B) bieten mehr Enterprise-Features (Request Validation, API Caching, WAF Integration, Usage Plans), sind aber deutlich teurer.

---

### Frage 41: [Networking & Security]
**Szenario:** Nutzer aus der Schweiz und Deutschland greifen auf die Wettplattform zu. Um gesetzliche Glücksspiel-Regulierungen einzuhalten, müssen Schweizer Nutzer zwingend auf Server in Zürich und deutsche Nutzer auf Server in Frankfurt geleitet werden. Welche Route 53 Routing Policy erzwingt dies?

- **(A)** Simple Routing
- **(B)** Geolocation Routing Policy
- **(C)** Weighted Routing Policy
- **(D)** Multivalue Answer Routing

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Geolocation Routing routet DNS-Anfragen basierend auf dem tatsächlichen geografischen Standort des Nutzers (Land, Kontinent oder US-Bundesstaat). Perfekt zur Durchsetzung von Lizenzen und Compliance-Vorschriften.

⚠️ **Prüfungsfalle:**
Falle: Geoproximity Routing routet nach geografischer Nähe zu Ressourcen (erfordert Route 53 Traffic Flow), während Geolocation strikt nach Benutzerherkunftsland trennt. Latency Routing (nicht in den Optionen) optimiert nach Millisekunden, garantiert aber keine Ländergrenzen.

---

### Frage 42: [Networking & Security]
**Szenario:** Die primäre Region der Wettplattform ist Frankfurt (eu-central-1). Fällt diese Region komplett aus, muss Route 53 den gesamten Datenverkehr automatisch auf eine statische Fehler- und Wartungsseite in einem S3-Bucket in Irland (eu-west-1) umleiten. Welche Policy setzt dies um?

- **(A)** Failover Routing Policy mit Route 53 Health Checks
- **(B)** Latency Routing Policy ohne Health Checks
- **(C)** Broadcast Routing
- **(D)** Round Robin DNS auf Betriebssystem-Ebene

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Failover Routing konfiguriert ein Primary/Secondary-Paar. Route 53 überwacht den Health Check des primären Endpunkts. Schlägt dieser fehl, schaltet Route 53 alle Anfragen automatisch auf die sekundäre Resource um.

⚠️ **Prüfungsfalle:**
Falle: Simple Routing (oder Latency ohne Health Checks) kann keine Ausfälle erkennen und sendet weiterhin Traffic an tote Endpunkte.

---

### Frage 43: [Networking & Security]
**Szenario:** Um betrügerische SQL-Injection-Angriffe und Cross-Site Scripting (XSS) auf die Wett-API abzuwehren, wo sollte AWS WAF bereitgestellt werden?

- **(A)** Direkt vor Amazon CloudFront, dem Application Load Balancer oder Amazon API Gateway.
- **(B)** Auf einer EC2 NAT-Instanz im privaten Subnetz.
- **(C)** Auf Amazon S3 Glacier Flexible Deep Archive.
- **(D)** In AWS IAM als Benutzerrichtlinie.

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
AWS WAF kann nahtlos vor CloudFront (an der Edge), Application Load Balancern oder API Gateways geschaltet werden, um schadhaften HTTP-Verkehr mit Web ACLs und Managed Rule Sets abzublocken.

⚠️ **Prüfungsfalle:**
Falle: WAF arbeitet auf Layer 7 (HTTP) und kann nicht auf NAT-Gateways, Routern oder EC2-Netzwerkkarten direkt als Softwarepaket installiert werden.

---

### Frage 44: [Networking & Security]
**Szenario:** Ein Solutions Architect muss archivierte Wett-Transaktionen für 10 Jahre revisionssicher speichern. Gesetzliche Auflagen verbieten es strikt, dass diese Daten – selbst von einem AWS Root-Administrator – vor Ablauf der 10 Jahre gelöscht oder überschrieben werden können. Welche Lösung erfüllt diese Vorgabe?

- **(A)** S3 Bucket Policies mit `Deny s3:DeleteObject`
- **(B)** S3 Glacier Vault Lock mit einer WORM-Richtlinie (Write Once, Read Many) im Compliance Mode
- **(C)** EBS Volume Snapshots mit täglicher Löschung
- **(D)** AWS KMS Schlüssel deaktivieren

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
S3 Glacier Vault Lock ermöglicht das Sperren von Tresor-Richtlinien im 'Compliance Mode'. Einmal gesperrt, kann die Richtlinie von NIEMANDEM (nicht einmal vom AWS Account Root User oder dem AWS Support) geändert oder vor Ablauf der Frist gelöscht werden (echtes WORM).

⚠️ **Prüfungsfalle:**
Falle: Bucket Policies (A) können vom Root-User oder berechtigten Admins jederzeit geändert oder aufgehoben werden und bieten keine unanfechtbare WORM-Compliance.

---

### Frage 45: [Networking & Security]
**Szenario:** Ein Unternehmen betreibt Backend-EC2-Instanzen in privaten Subnetzen. Die Entwickler müssen sich zur Fehlerbehebung sicher per SSH/Terminal auf die Instanzen verbinden, ohne dass Bastion Hosts (Jump Hosts), öffentliche IPs oder offene Port-22-Inbound-Regeln in Security Groups existieren. Welche AWS-Lösung ist Best Practice?

- **(A)** AWS Systems Manager Session Manager (SSM)
- **(B)** Einen öffentlichen Bastion Host mit offenem Port 22 in ein öffentliches Subnetz stellen
- **(C)** Telnet über Port 23 aktivieren
- **(D)** Das Root-Passwort in die User-Data-Skripte schreiben

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
AWS Systems Manager Session Manager ermöglicht sicheren Konsolenzugriff per Browser oder AWS CLI über den installierten SSM Agent und HTTPS (Outbound Port 443). Es sind keine offenen Inbound-Ports (Port 22 geschlossen!), keine Bastion Hosts und keine öffentlichen IPs nötig.

⚠️ **Prüfungsfalle:**
Falle: Bastion Hosts (B) waren die alte Lösung vor 2018, erfordern aber Pflege, Security-Patching und offene Ports. In modernen SAA-C03 Prüfungen ist 'SSM Session Manager' immer die korrekte Antwort für sicheren Serverzugriff.

---

### Frage 46: [Networking & Security]
**Szenario:** Ein Security-Auditor stellt fest, dass Entwickler versehentlich S3-Buckets mit sensiblen Ausweiskopien öffentlich ins Internet gestellt haben. Welche AWS-Einstellung auf Account-Ebene verhindert dauerhaft und zentral, dass jemals ein S3-Bucket oder Objekt öffentlich freigegeben werden kann?

- **(A)** S3 Block Public Access auf Account-Ebene aktivieren
- **(B)** Alle VPC Internet Gateways löschen
- **(C)** CloudFront Origin Access Control (OAC) deaktivieren
- **(D)** IAM Root-Passwort ändern

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Amazon S3 Block Public Access auf Account-Ebene überschreibt alle bestehenden und zukünftigen Bucket Policies und ACLs und blockiert jeglichen öffentlichen Zugriff zentral und unumstößlich.

⚠️ **Prüfungsfalle:**
Falle: Das Löschen von Internet Gateways (B) bricht die gesamte Netzwerkinfrastruktur der VPCs ab, schützt aber keine globalen S3-Endpunkte außerhalb der VPC.

---

### Frage 47: [Networking & Security]
**Szenario:** Wie funktioniert das Envelope Encryption (Umschlagverschlüsselung) Prinzip in AWS KMS, das zum Schutz von Datenbank-Backups und S3-Dateien eingesetzt wird?

- **(A)** KMS verschlüsselt alle Daten direkt im KMS-Speicher.
- **(B)** Ein Customer Master Key (KMS Key) verschlüsselt einen lokalen Plaintext Data Key (Datenschlüssel), und dieser Data Key verschlüsselt die eigentlichen Nutzdaten.
- **(C)** Daten werden per E-Mail in einem virtuellen Umschlag versendet.
- **(D)** Ein Passwort wird in einer Textdatei auf S3 abgelegt.

**Richtige Antwort: (B)**

💡 **Die Architekten-Erklärung:**
Bei der Envelope Encryption verschlüsselt der KMS Key (Master Key) niemals die Gigabytes an Nutzdaten direkt (KMS hat ein Limit von 4 KB pro Request). Stattdessen generiert KMS einen Daten-Schlüssel (Data Key). Der Klartext-Data-Key verschlüsselt die Nutzdaten und wird danach aus dem Speicher gelöscht; nur der verschlüsselte Data Key wird neben den Daten gespeichert.

⚠️ **Prüfungsfalle:**
Falle: KMS kann Daten über 4 KB nicht direkt verschlüsseln (A). Dafür ist immer Envelope Encryption mit Data Keys erforderlich.

---

### Frage 48: [Networking & Security]
**Szenario:** Eine globale Sportwetten-App speichert Nutzer-Fotos und Wettbelege in einem S3-Bucket. Nutzer in Australien berichten über langsame Upload-Geschwindigkeiten nach Frankfurt. Wie kann der Upload über weite Distanzen beschleunigt werden, ohne den Bucket umzuziehen?

- **(A)** Amazon S3 Transfer Acceleration aktivieren
- **(B)** Amazon S3 Glacier Instant Retrieval nutzen
- **(C)** Die MTU-Größe des australischen WLAN-Routers anpassen
- **(D)** Den S3-Bucket in ein ZIP-Archiv umwandeln

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
S3 Transfer Acceleration nutzt das weltweite Netz der CloudFront Edge Locations. Der Upload des Nutzers wird am nächstgelegenen Edge Point ins optimierte, private AWS-Backbone-Netzwerk eingespeist und mit hoher Geschwindigkeit zum Ziel-Bucket geroutet.

⚠️ **Prüfungsfalle:**
Falle: Glacier (B) ist eine Archiv-Speicherklasse für selten abgerufene Daten und beschleunigt keine Uploads.

---

### Frage 49: [Networking & Security]
**Szenario:** Zwei VPCs in verschiedenen AWS-Regionen (Frankfurt und Irland) müssen sicher und mit geringer Latenz miteinander kommunizieren, um Wettergebnisse abzugleichen. Die Verbindung darf niemals über das öffentliche Internet laufen. Welche Lösung ist am einfachsten und performantesten?

- **(A)** Inter-Region VPC Peering
- **(B)** Ein Software-VPN über das öffentliche Internet aufbauen
- **(C)** Daten über öffentliche S3-Buckets austauschen
- **(D)** Einen Classic Load Balancer in beiden VPCs koppeln

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
Inter-Region VPC Peering verbindet VPCs über das private AWS-Backbone-Netzwerk ohne Single Point of Failure, ohne Verschlüsselungsengpässe und ohne den Datenverkehr über das öffentliche Internet zu leiten.

⚠️ **Prüfungsfalle:**
Falle: Ein Software-VPN (B) hat Bandbreitenbegrenzungen, erhöht die Latenz und läuft über das unzuverlässige öffentliche Internet.

---

### Frage 50: [Networking & Security]
**Szenario:** Um regulatorischen Vorschriften für Glücksspielanbieter zu genügen, muss jedes Mal, wenn ein Administrator eine AWS-Ressource ändert oder ein API-Aufruf erfolgt, dieser unveränderlich protokolliert werden. Welcher AWS-Dienst liefert diesen vollständigen Prüfpfad (Audit Trail)?

- **(A)** AWS CloudTrail mit aktivierter Log File Validation und Auslieferung in einen gesicherten S3-Bucket
- **(B)** Amazon CloudWatch Metrics
- **(C)** AWS X-Ray Tracing
- **(D)** AWS Cost Explorer

**Richtige Antwort: (A)**

💡 **Die Architekten-Erklärung:**
AWS CloudTrail zeichnet alle Account-Aktivitäten und API-Aufrufe (wer, wann, welche IP, welcher API-Call) lückenlos auf. 'Log File Validation' stellt kryptografisch sicher, dass Protokolldateien nicht manipuliert oder gelöscht wurden.

⚠️ **Prüfungsfalle:**
Falle: CloudWatch (B) sammelt Leistungs-Metriken (CPU, RAM, Disk) und Anwendungslogs, ist aber kein Audit-Trail für API-Governance wie CloudTrail.

---

