# -*- coding: utf-8 -*-
"""
Generates the 50 real SAA-C03 MCQs with:
- German scenario
- 4 Options (A, B, C, D)
- Correct Option
- Detailed Architectural Explanation (in German)
- Exam Trap Alert ("Die Prüfungsfalle")
And writes to JSON, Markdown, and the interactive HTML dashboard.
"""

import json
import os

ep_dir = r"storage\aws_saa\episodes\ep01_betting_app"
os.makedirs(ep_dir, exist_ok=True)

mcqs = [
    # ================= PILLAR 1: HIGH AVAILABILITY, RESILIENCE & COMPUTE (Q1-Q10) =================
    {
        "id": 1,
        "pillar": "Compute & High Availability",
        "question": "Ein Online-Wettbüro betreibt eine Webanwendung auf Amazon EC2-Instanzen hinter einem Application Load Balancer (ALB). Während wichtiger Fußballspiele explodiert der Datenverkehr plötzlich innerhalb weniger Sekunden. Welche Auto-Scaling-Richtlinie sollte der Solutions Architect konfigurieren, um am schnellsten auf unvorhersehbare Lastspitzen zu reagieren?",
        "options": {
            "A": "Eine Simple Scaling Policy basierend auf der durchschnittlichen CPU-Auslastung der letzten 15 Minuten.",
            "B": "Eine Target Tracking Scaling Policy mit einer Zielauslastung von 50% CPU-Nutzung.",
            "C": "Eine Step Scaling Policy basierend auf CloudWatch-Alarmen mit einer kurzen Aggregationsperiode von 1 Minute.",
            "D": "Scheduled Scaling basierend auf den Spielplänen der Bundesliga."
        },
        "correct": "C",
        "explanation": "Step Scaling reagiert am flexibelsten und schnellsten auf plötzliche Lastspitzen, da abgestufte Skalierungsschritte (z. B. +2 Instanzen bei 60% CPU, +10 Instanzen bei 80% CPU) ohne Cooldown-Verzögerung sofort ausgeführt werden. Target Tracking ist hervorragend für gleichmäßig ansteigende Last, reagiert bei extremen Bursts jedoch träger als gezielte Step-Regeln mit 1-Minuten-CloudWatch-Perioden.",
        "trap": "Falle: 'Scheduled Scaling' (D) hilft nur bei vorab planbaren Zeiten, nicht aber bei unvorhersehbaren Ereignissen (z. B. Verlängerung oder Elfmeterschießen). Simple Scaling (A) blockiert durch den Cooldown-Timer weitere Instanzen, bis der erste Timer abgelaufen ist."
    },
    {
        "id": 2,
        "pillar": "Compute & High Availability",
        "question": "Die Backend-Engine für die Wettabrechnung läuft auf Amazon ECS. Die Architektur verlangt, dass während Spitzenzeiten Hunderte Container innerhalb von 30 Sekunden gestartet werden, ohne dass das Team das zugrundeliegende Betriebssystem, Patching oder Server-Kapazitäten verwalten muss. Welche Lösung minimiert den betrieblichen Aufwand (least operational overhead)?",
        "options": {
            "A": "Amazon ECS mit EC2 Launch Type und konfiguriertem EC2 Auto Scaling.",
            "B": "Amazon ECS mit AWS Fargate Launch Type.",
            "C": "Kubernetes auf Amazon EC2 Instanzen mit Keda Autoscaler.",
            "D": "Amazon EKS mit Fargate Profiles und manueller Node-Group-Skalierung."
        },
        "correct": "B",
        "explanation": "AWS Fargate ist die serverlose Compute-Engine für Container. Sie erfordert keinerlei Serververwaltung, OS-Patching oder Kapazitätsplanung. Bei Lastspitzen startet Fargate Container direkt auf AWS-verwalteter Infrastruktur und erfüllt das Kriterium 'least operational overhead' perfekt.",
        "trap": "Falle: EC2 Launch Type (A) verlangt das Verwalten von EC2-Instanzen, AMI-Updates und Auto-Scaling-Gruppen. EKS (D) hat deutlich mehr Management-Overhead als natives ECS Fargate."
    },
    {
        "id": 3,
        "pillar": "Compute & High Availability",
        "question": "Eine Wettplattform muss extrem hohe Netzwerkdurchsätze bei minimaler Latenz im Mikrosekundenbereich bewältigen. Die Anwendung empfängt Millionen roher TCP-Verbindungen von weltweiten Wettterminals. Welcher Load Balancer sollte gewählt werden?",
        "options": {
            "A": "Application Load Balancer (ALB)",
            "B": "Network Load Balancer (NLB)",
            "C": "Classic Load Balancer (CLB)",
            "D": "Gateway Load Balancer (GWLB)"
        },
        "correct": "B",
        "explanation": "Network Load Balancer (NLB) arbeitet auf Layer 4 (Transport Layer - TCP/UDP) und ist für Millionen Anfragen pro Sekunde bei extrem niedrigen Latenzen (Mikrosekunden) und statischen IP-Adressen (Elastic IPs pro AZ) ausgelegt.",
        "trap": "Falle: ALB (A) arbeitet auf Layer 7 (HTTP/HTTPS) und führt Paketinspektionen durch, was eine geringfügig höhere Latenz mit sich bringt. GWLB (D) dient zur Einbindung von Drittanbieter-Firewalls/Appliances."
    },
    {
        "id": 4,
        "pillar": "Compute & High Availability",
        "question": "Ein Solutions Architect entwirft eine Multi-Tier-Architektur für eine Wettanwendung in der Region Frankfurt (eu-central-1). Welche Konfiguration garantiert Hochverfügbarkeit (High Availability) gegen den Ausfall eines gesamten Rechenzentrums?",
        "options": {
            "A": "Bereitstellung aller EC2-Instanzen in einer einzigen Availability Zone mit Placement Group 'Cluster'.",
            "B": "Bereitstellung von EC2-Instanzen über mindestens zwei Availability Zones hinter einem Application Load Balancer.",
            "C": "Nutzung einer einzelnen EC2-Instanz des Typs u-12tb1.112metal in Verbindung mit täglichen EBS-Snapshots.",
            "D": "Replikation von Instanzen über Frankfurt (eu-central-1) und Irland (eu-west-1) mit synchronem Datenbank-Write."
        },
        "correct": "B",
        "explanation": "Das Grundprinzip von High Availability in AWS ist die Verteilung von zustandslosen Compute-Instanzen über mindestens zwei (besser drei) getrennte Availability Zones (AZs) innerhalb derselben Region hinter einem multi-AZ-fähigen Load Balancer.",
        "trap": "Falle: Ein Cluster Placement Group (A) packt Instanzen physisch nah zusammen für Low Latency, erhöht aber das Ausfallrisiko (Single Point of Failure). Synchroner Write über zwei Regionen (D) scheitert an physikalischer Netzwerklatenz."
    },
    {
        "id": 5,
        "pillar": "Compute & High Availability",
        "question": "Die Wettplattform möchte Kosten für unkritische Batch-Worker senken, die historische Rennergebnisse analysieren. Die Jobs können unterbrochen werden und laufen nachts für 4 Stunden. Welche EC2-Kaufoption bietet die maximale Kostenersparnis?",
        "options": {
            "A": "On-Demand Instances",
            "B": "Reserved Instances (3 Jahre, All Upfront)",
            "C": "Spot Instances",
            "D": "Dedicated Hosts"
        },
        "correct": "C",
        "explanation": "Spot Instances bieten bis zu 90% Rabatt gegenüber On-Demand-Preisen und sind ideal für fehlertolerante, zustandslose und unterbrechbare Batch-Workloads.",
        "trap": "Falle: Reserved Instances (B) bieten zwar hohe Rabatte, verpflichten aber zu 1 oder 3 Jahren kontinuierlicher Zahlung. Für temporäre Batch-Jobs, die nur 4 Stunden laufen, sind Spot Instances unschlagbar günstig."
    },
    {
        "id": 6,
        "pillar": "Compute & High Availability",
        "question": "Eine Auto Scaling Gruppe (ASG) soll neue EC2-Instanzen innerhalb von 20 Sekunden startbereit machen. Aktuell dauert der Start 8 Minuten, weil ein User-Data-Bash-Skript beim Booten Docker-Images zieht, Software-Pakete kompiliert und Daten herunterlädt. Wie sollte der Architect die Startzeit optimieren?",
        "options": {
            "A": "Die EC2-Instanzgröße auf c5.18xlarge erhöhen, damit das Bash-Skript schneller läuft.",
            "B": "Ein Golden AMI mit EC2 Image Builder erstellen, das alle Pakete, Docker-Images und Abhängigkeiten vorinstalliert hat.",
            "C": "Ein Lambda-Skript schreiben, das alle 5 Minuten Instanzen im Voraus startet.",
            "D": "Das User Data Skript durch einen Cronjob auf der Instanz ersetzen."
        },
        "correct": "B",
        "explanation": "Ein 'Golden AMI' (vorgebackenes Image) enthält bereits alle Bibliotheken, Docker-Images und Konfigurationen. Beim Start muss die ASG keine Zeit für Downloads oder Installationen verschwenden; die Instanz bootet und ist sofort einsatzbereit.",
        "trap": "Falle: Größere Instanzen (A) beschleunigen zwar die CPU, aber Netzwerk-Downloads und APT-Installs dauern trotzdem Minuten. In der SAA-C03 Prüfung ist 'Golden AMI via EC2 Image Builder' immer die Musterlösung für langsame User-Data-Skripte."
    },
    {
        "id": 7,
        "pillar": "Compute & High Availability",
        "question": "Ein Entwicklerteam möchte Microservices auf AWS bereitstellen. Einige Services laufen nur für 200 Millisekunden, wenn ein Tor fällt, und verarbeiten Ereignisse. Andere Services sind langlebige Hintergrundprozesse, die kontinuierlich Quoten berechnen. Welche Kombination aus AWS-Services ist am kostengünstigsten und architektonisch saubersten?",
        "options": {
            "A": "AWS Lambda für die kurzlebigen Tor-Ereignisse; Amazon ECS mit Fargate für die langlebigen Hintergrundprozesse.",
            "B": "AWS Lambda für beide Workloads, wobei die langlebigen Prozesse alle 15 Minuten rekursiv neu gestartet werden.",
            "C": "Amazon EC2 On-Demand für beide Workloads auf einer gemeinsamen großen Instanz.",
            "D": "AWS Step Functions ohne Compute-Ressourcen."
        },
        "correct": "A",
        "explanation": "Lambda ist optimal für ereignisgesteuerte, sub-sekündliche Spitzenlasten (Abrechnung nach Millisekunden). Langlebige Prozesse (>15 Minuten) können nicht auf Lambda laufen (15-Minuten-Timeout) und gehören auf ECS Fargate oder EC2.",
        "trap": "Falle: Lambda hat ein hartes Timeout von 15 Minuten. Workarounds mit rekursivem Neustart (B) sind fehleranfällig, verletzen Best Practices und werden in der Prüfung als falsch bewertet."
    },
    {
        "id": 8,
        "pillar": "Compute & High Availability",
        "question": "Ein Solutions Architect muss sicherstellen, dass EC2-Instanzen in einer Auto Scaling Gruppe gleichmäßig über 3 Verfügbarkeitszonen verteilt bleiben. Wenn eine Instanz in AZ-a ungesund wird, was unternimmt die ASG standardmäßig?",
        "options": {
            "A": "Sie wartet 24 Stunden, bevor sie die Instanz neu startet.",
            "B": "Sie beendet die ungesunde Instanz und startet eine neue Instanz in derselben Availability Zone (AZ-a), um die Zonen-Balance zu wahren.",
            "C": "Sie verschiebt die Festplatte (EBS-Volume) sofort in eine andere Zone.",
            "D": "Sie alarmiert den Systemadministrator via SNS, führt aber keine automatischen Aktionen aus."
        },
        "correct": "B",
        "explanation": "Die ASG strebt immer ein ausgewogenes Gleichgewicht über alle konfigurierten AZs an. Fällt eine Instanz in AZ-a aus, terminiert die ASG diese und launcht den Ersatz in derselben AZ-a.",
        "trap": "Falle: EBS-Volumes sind an eine spezifische AZ gebunden und können nicht einfach 'on-the-fly' in eine andere AZ verschoben werden (C)."
    },
    {
        "id": 9,
        "pillar": "Compute & High Availability",
        "question": "Welche Health-Check-Konfiguration sollte am Application Load Balancer für die Wett-API gewählt werden, um zu verhindern, dass Anfragen an Instanzen gesendet werden, deren interne Datenbank-Verbindung blockiert ist?",
        "options": {
            "A": "Ein simpler TCP-Ping auf Port 80.",
            "B": "Ein HTTP-Health-Check auf einen dedizierten Deep-Health-Endpoint (z. B. '/health/deep'), der Datenbank- und Cache-Verbindungen prüft und HTTP 200 zurückgibt.",
            "C": "Deaktivierung der Health Checks zur Schonung der Systemressourcen.",
            "D": "Ein CloudWatch CPU-Alarm, der den ALB steuert."
        },
        "correct": "B",
        "explanation": "Ein dedizierter Deep-Health-Check-Pfad testet, ob die Anwendung nicht nur HTTP-Pakete annimmt, sondern ob interne Abhängigkeiten (Datenbank, Cache) funktionsfähig sind. Nur bei Erfolg meldet er HTTP 200.",
        "trap": "Falle: Ein TCP-Ping (A) meldet 'healthy', selbst wenn der Webserver einen internen 500 Internal Server Error wirft, da der TCP-Port offen ist."
    },
    {
        "id": 10,
        "pillar": "Compute & High Availability",
        "question": "Eine Wettanwendung speichert Session-Zustände lokal im Arbeitsspeicher der EC2-Instanzen. Nutzer beschweren sich, dass sie beim Aktualisieren der Seite plötzlich abgemeldet werden. Wie sollte die Architektur modernisiert werden, um dem Well-Architected Framework zu entsprechen?",
        "options": {
            "A": "Sticky Sessions (Session Affinity) auf dem ALB dauerhaft aktivieren.",
            "B": "Die Anwendung zustandslos (stateless) gestalten und Session-Daten in Amazon ElastiCache for Redis oder DynamoDB auslagern.",
            "C": "Die Auto-Scaling-Gruppe auf maximal 1 Instanz begrenzen.",
            "D": "EBS Multi-Attach verwenden, um den Speicher aller Instanzen zu koppeln."
        },
        "correct": "B",
        "explanation": "Das Well-Architected Framework fordert 'Stateless Compute Layers'. Session-Zustände gehören in einen schnellen, zentralen Shared Cache (ElastiCache Redis) oder eine NoSQL-Datenbank (DynamoDB). Dadurch kann jede EC2-Instanz jeden Request bedienen.",
        "trap": "Falle: Sticky Sessions (A) lösen das Problem zwar kurzfristig, verhindern aber echte Lastverteilung und brechen zusammen, wenn eine Instanz skaliert oder abstürzt. In der SAA-C03 Prüfung ist Stateless + Distributed Cache immer die überlegene Architekten-Lösung."
    },

    # ================= PILLAR 2: DECOUPLING & EVENT-DRIVEN ARCHITECTURE (Q11-Q20) =================
    {
        "id": 11,
        "pillar": "Decoupling & Messaging",
        "question": "Bei der Platzierung von Live-Wetten muss sichergestellt werden, dass Wetten strikt in der Reihenfolge ihres Eingangs verarbeitet werden und keine Wette doppelt verbucht wird. Welche Messaging-Lösung erfüllt diese Anforderungen?",
        "options": {
            "A": "Amazon SQS Standard Queue",
            "B": "Amazon SQS FIFO Queue mit MessageDeduplicationId und MessageGroupId",
            "C": "Amazon SNS Topic mit SMS-Abonnenten",
            "D": "Amazon Simple Email Service (SES)"
        },
        "correct": "B",
        "explanation": "Amazon SQS FIFO garantiert First-In-First-Out-Zustellung und Exactly-Once-Processing. Über die MessageGroupId wird die Reihenfolge für Gruppen (z. B. pro Benutzer oder Spiel) garantiert; die MessageDeduplicationId verhindert doppelte Nachrichten.",
        "trap": "Falle: SQS Standard (A) bietet nur 'Best-effort ordering' (Reihenfolge kann variieren) und 'At-least-once delivery' (Duplikate sind möglich)."
    },
    {
        "id": 12,
        "pillar": "Decoupling & Messaging",
        "question": "Ein Worker-Prozess stürzt regelmäßig ab, wenn er fehlerhafte Wett-Payloads verarbeitet. Dadurch verbleibt die Nachricht in der SQS-Queue und blockiert nach Ablauf des Visibility Timeouts wiederholt andere Worker. Wie kann der Architect diesen 'Poison Pill'-Effekt verhindern?",
        "options": {
            "A": "Den Visibility Timeout auf 0 Sekunden setzen.",
            "B": "Eine Dead-Letter Queue (DLQ) mit einer maxReceiveCount-Bedingung konfigurieren.",
            "C": "Die gesamte SQS Queue nach jedem Absturz löschen und neu anlegen.",
            "D": "Die maximale Nachrichtengröße auf 1 KB reduzieren."
        },
        "correct": "B",
        "explanation": "Eine Dead-Letter Queue (DLQ) fängt Nachrichten ab, die nach einer bestimmten Anzahl von Versuchen (maxReceiveCount, z.B. 3 oder 5) nicht erfolgreich verarbeitet wurden. Dadurch wird die Hauptqueue nicht blockiert und Entwickler können die fehlerhaften Nachrichten isoliert analysieren.",
        "trap": "Falle: Den Visibility Timeout auf 0 zu setzen (A) verschlimmert das Problem sofort, da die fehlerhafte Nachricht ohne Pause im Dauerloop verarbeitet wird."
    },
    {
        "id": 13,
        "pillar": "Decoupling & Messaging",
        "question": "Wenn ein Tor bestätigt wird, müssen drei verschiedene Systeme zeitgleich benachrichtigt werden: die Quoten-Engine, das Push-Benachrichtigungssystem für Mobile-Apps und das Betrugserkennungssystem. Welche Architektur setzt das Fan-Out-Pattern am effizientesten um?",
        "options": {
            "A": "Der API-Server sendet sequenziell drei separate HTTP-Requests an jedes System.",
            "B": "Veröffentlichung des Ereignisses auf einem Amazon SNS Topic, das drei separate Amazon SQS Queues als Abonnenten hat (SNS Fan-Out zu SQS).",
            "C": "Speichern des Tors in einer Textdatei auf einem S3-Bucket und stündliches Polling.",
            "D": "Nutzung einer einzelnen SQS-Standard-Queue, aus der alle drei Systeme gleichzeitig lesen."
        },
        "correct": "B",
        "explanation": "Das klassische SNS-to-SQS Fan-Out-Muster publiziert eine Nachricht einmal an ein SNS Topic. Mehrere SQS-Queues abonnieren dieses Topic. Jedes Teilsystem erhält eine eigene Queue und kann die Nachricht im eigenen Tempo unabhängig verarbeiten.",
        "trap": "Falle: Wenn mehrere Systeme aus einer einzelnen SQS-Queue lesen (D), stiehlt ein System dem anderen die Nachricht weg, da eine SQS-Nachricht standardmäßig nur von einem Konsumenten verarbeitet wird!"
    },
    {
        "id": 14,
        "pillar": "Decoupling & Messaging",
        "question": "Ein Buchmacher sendet kontinuierlich Millionen von Live-Quoten-Updates pro Sekunde. Mehrere Analyse-Anwendungen müssen denselben Datenstrom in Echtzeit und mit Möglichkeit zur historischen Wiederholung (Replay bis zu 7 Tage) konsumieren. Welcher Service ist die beste Wahl?",
        "options": {
            "A": "Amazon SQS Standard Queue",
            "B": "Amazon Kinesis Data Streams",
            "C": "Amazon SNS",
            "D": "AWS Step Functions"
        },
        "correct": "B",
        "explanation": "Amazon Kinesis Data Streams ist für massive Streaming-Daten mit mehreren parallelen Readern (Multi-Consumer) und konfigurierbarer Datenaufbewahrung (Retention bis zu 365 Tage, standardmäßig 24h bis 7 Tage) konzipiert. Konsumenten können Datenströme erneut abspielen (Replay).",
        "trap": "Falle: SQS (A) löscht Nachrichten nach dem Konsumieren; Replay ist unmöglich. SNS (C) speichert Nachrichten nicht ab (kein Puffer / kein Replay)."
    },
    {
        "id": 15,
        "pillar": "Decoupling & Messaging",
        "question": "Ein Worker benötigt typischerweise 45 Sekunden, um eine komplexe Wette zu validieren und abzurechnen. Der Standard Visibility Timeout der SQS Queue beträgt jedoch 30 Sekunden. Was geschieht in diesem System?",
        "options": {
            "A": "Die Nachricht wird nach 30 Sekunden automatisch gelöscht.",
            "B": "Die Nachricht wird nach 30 Sekunden wieder für andere Worker sichtbar und wird fälschlicherweise ein zweites Mal parallel verarbeitet.",
            "C": "Der Worker stürzt mit einem Timeout-Fehler ab.",
            "D": "SQS erhöht den Timeout automatisch auf 10 Minuten."
        },
        "correct": "B",
        "explanation": "Wenn der Visibility Timeout abläuft, bevor der Worker die Nachricht löscht, nimmt SQS an, der Worker sei abgestürzt, und stellt die Nachricht wieder in die Queue. Ein anderer Worker schnappt sich dieselbe Nachricht -> Doppelverarbeitung!",
        "trap": "Falle: SQS verlängert Timeouts nicht automatisch (D). Die Lösung im Code lautet: Entweder den Visibility Timeout der Queue auf 60–90 Sekunden setzen oder den API-Aufruf `ChangeMessageVisibility` nutzen."
    },
    {
        "id": 16,
        "pillar": "Decoupling & Messaging",
        "question": "Um Kosten für Amazon SQS Abfragen zu minimieren und leere Antworten zu vermeiden, welche Konfiguration sollte das Entwicklerteam aktivieren?",
        "options": {
            "A": "Short Polling mit WaitTimeSeconds = 0",
            "B": "Long Polling mit WaitTimeSeconds = 20",
            "C": "BatchSize = 1 und ständiges Dauerabfragen",
            "D": "Dead-Letter Queue mit 1 Sekunde Verzögerung"
        },
        "correct": "B",
        "explanation": "Long Polling (WaitTimeSeconds bis zu 20) lässt den Receive-Aufruf warten, bis mindestens eine Nachricht verfügbar ist. Das reduziert leere Antworten (Empty Receives) drastisch und spart signifikant API-Kosten.",
        "trap": "Falle: Short Polling (A) antwortet sofort, auch wenn keine Nachrichten da sind, was zu Millionen unnötigen, kostenpflichtigen API-Aufrufen führt."
    },
    {
        "id": 17,
        "pillar": "Decoupling & Messaging",
        "question": "Ein Solutions Architect möchte Microservices über asynchrone Ereignisse koppeln. Das System muss Ereignisse basierend auf flexiblen JSON-Attributen filtern und direkt an über 20 verschiedene AWS- und SaaS-Ziele (wie Datadog, PagerDuty, Lambda) weiterleiten. Welcher Service bietet die modernste native Integration?",
        "options": {
            "A": "Amazon SQS",
            "B": "Amazon EventBridge (früher CloudWatch Events)",
            "C": "Amazon SES",
            "D": "AWS AppSync"
        },
        "correct": "B",
        "explanation": "Amazon EventBridge ist der serverlose Event-Bus von AWS. Er bietet inhaltsbasierte Ereignisfilterung (Content-based filtering) und native Integrationen mit AWS-Services sowie Drittanbieter-SaaS-Plattformen.",
        "trap": "Falle: SQS (A) ist eine simple Punkt-zu-Punkt-Warteschlange ohne intelligentes Event-Routing oder SaaS-Integrationen."
    },
    {
        "id": 18,
        "pillar": "Decoupling & Messaging",
        "question": "Eine Wett-Transaktion erfordert die Ausführung von vier Schritten: 1. Guthaben prüfen, 2. Wette reservieren, 3. Kreditkarte belasten, 4. Quittung versenden. Schlägt Schritt 3 fehl, müssen Schritt 2 und 1 kompensiert (rückgängig gemacht) werden (Saga-Pattern). Welcher AWS-Service orchestriert diesen Ablauf am besten?",
        "options": {
            "A": "AWS Step Functions mit State Machine",
            "B": "Amazon Kinesis Data Firehose",
            "C": "Amazon EC2 Cron-Job",
            "D": "AWS Elastic Beanstalk Worker Environment"
        },
        "correct": "A",
        "explanation": "AWS Step Functions ist der De-facto-Standard zur Orchestrierung verteilter Microservice-Transaktionen und Workflows (Saga Pattern) mit integriertem Error Handling, Retry-Logik und Catch/Compensating Branches.",
        "trap": "Falle: Firehose (B) ist ein Streaming-ETL-Tool zum Laden von Daten in S3/Redshift und kann keine Geschäftslogik oder Transaktionen orchestrieren."
    },
    {
        "id": 19,
        "pillar": "Decoupling & Messaging",
        "question": "Ein Kinesis Data Stream verzeichnet den Fehler 'WriteProvisionedThroughputExceeded'. Was ist die schnellste und architektonisch sauberste Maßnahme, um den Durchsatz sofort zu erhöhen?",
        "options": {
            "A": "Den Kinesis Stream löschen und durch SQS Standard ersetzen.",
            "B": "Die Anzahl der Shards im Kinesis Stream erhöhen (Resharding) oder den Stream auf den 'On-Demand Capacity Mode' umstellen.",
            "C": "Die Datensätze vor dem Senden unkomprimiert lassen.",
            "D": "Den Retention-Zeitraum von 24 Stunden auf 7 Tage verlängern."
        },
        "correct": "B",
        "explanation": "Jeder Shard in Kinesis liefert 1 MB/s bzw. 1.000 Records/s Write-Kapazität. Überschreitet der Traffic diese Grenze, tritt ThroughputExceeded auf. Erhöhung der Shard-Zahl oder die Aktivierung des On-Demand Modes löst den Engpass sofort.",
        "trap": "Falle: Eine Verlängerung der Retention (D) ändert nur die Speicherdauer, nicht aber die Schreibrate (Durchsatz)."
    },
    {
        "id": 20,
        "pillar": "Decoupling & Messaging",
        "question": "Eine Wett-Applikation muss sicherstellen, dass bei der Übertragung sensibler Kreditkartendaten und Wetteinsätze über Amazon SQS die Daten im Ruhezustand (at rest) verschlüsselt sind. Welche Lösung erfüllt Compliance-Vorgaben bei geringstem Administrationsaufwand?",
        "options": {
            "A": "Serverseitige Verschlüsselung (SSE) auf der SQS Queue mit AWS KMS (SSE-SQS oder SSE-KMS) aktivieren.",
            "B": "Die Nachrichten vor dem Absenden manuell mit einem PGP-Schlüssel auf dem Webserver verschlüsseln.",
            "C": "Ein SSL/TLS-Zertifikat auf dem EC2-Worker installieren.",
            "D": "SQS in einem privaten VPC-Subnetz ohne Internet-Gateway betreiben."
        },
        "correct": "A",
        "explanation": "SQS bietet native serverseitige Verschlüsselung mit AWS KMS (SSE-KMS oder SSE-SQS). Ein Klick bzw. ein CloudFormation-Attribut genügt, um alle Nachrichten transparent im Ruhezustand zu verschlüsseln.",
        "trap": "Falle: Manuelle Client-seitige PGP-Verschlüsselung (B) bedeutet massiven Entwicklungs- und Schlüsselverwaltungsaufwand und widerspricht dem Grundsatz 'least operational overhead'."
    },

    # ================= PILLAR 3: DATABASES & IN-MEMORY CACHING (Q21-Q30) =================
    {
        "id": 21,
        "pillar": "Databases & In-Memory Caching",
        "question": "Die Wettquoten für Live-Spiele werden millionenfach pro Minute abgefragt. Die Quoten ändern sich ständig, erfordern Latenzen unter 1 Millisekunde und komplexe Datenstrukturen wie geordnete Sets (Sorted Sets für Live-Ranglisten). Welcher In-Memory-Cache ist ideal?",
        "options": {
            "A": "Amazon ElastiCache for Memcached",
            "B": "Amazon ElastiCache for Redis",
            "C": "Amazon RDS for PostgreSQL",
            "D": "AWS Storage Gateway"
        },
        "correct": "B",
        "explanation": "ElastiCache for Redis unterstützt fortgeschrittene Datenstrukturen (Sorted Sets, Hashes, Lists, Bitmaps), bietet Multi-AZ-Replikation mit automatischem Failover und liefert Sub-Millisekunden-Latenz.",
        "trap": "Falle: Memcached (A) ist ein reiner einfacher Key-Value-Store ohne Unterstützung komplexer Datenstrukturen, ohne Persistenz und ohne automatisches Multi-AZ Failover."
    },
    {
        "id": 22,
        "pillar": "Databases & In-Memory Caching",
        "question": "Ein Solutions Architect entwirft die Datenbank für Benutzerguthaben. Wenn ein Nutzer eine Wette platziert, muss das Guthaben in Tabelle A verringert und zeitgleich der Wettschein in Tabelle B angelegt werden. Entweder beides gelingt oder beides schlägt fehl. Welche Amazon DynamoDB Funktion garantiert dieses atomare Verhalten?",
        "options": {
            "A": "DynamoDB BatchWriteItem",
            "B": "DynamoDB TransactWriteItems",
            "C": "DynamoDB Global Secondary Indexes",
            "D": "DynamoDB ConsistentRead = True"
        },
        "correct": "B",
        "explanation": "DynamoDB Transactions (`TransactWriteItems`) bietet vollumfängliche ACID-Garantie (Atomicity, Consistency, Isolation, Durability) über mehrere Items und Tabellen hinweg. Schlägt eine Operation fehl, wird die gesamte Transaktion rückgängig gemacht.",
        "trap": "Falle: `BatchWriteItem` (A) führt Operationen parallel aus, ist aber NICHT transaktional! Wenn ein Item fehlschlägt, können andere trotzdem geschrieben werden (Teilerfolg/Inkonsistenz)."
    },
    {
        "id": 23,
        "pillar": "Databases & In-Memory Caching",
        "question": "Die relationale Reporting-Datenbank auf Amazon Aurora MySQL erfährt während Spielabenden eine extreme Last durch reine SELECT-Leseabfragen der Analysten, wodurch die Hauptdatenbank verlangsamt wird. Wie kann die Lese-Performance sofort skaliert werden?",
        "options": {
            "A": "Eine Multi-AZ-Bereitstellung aktivieren.",
            "B": "Bis zu 15 Aurora Read Replicas hinzufügen und den Aurora Reader Endpoint in der Reporting-Software hinterlegen.",
            "C": "Die Primär-Instanz täglich manuell auf db.r6g.16xlarge skalieren.",
            "D": "Den Aurora Storage von EBS gp2 auf io2 umstellen."
        },
        "correct": "B",
        "explanation": "Aurora erlaubt bis zu 15 Read Replicas mit minimalem Replikations-Lag (<10ms). Über den automatischen 'Reader Endpoint' wird der Leseverkehr per Load Balancing gleichmäßig über alle Replicas verteilt, wodurch die Writer-Instanz entlastet wird.",
        "trap": "Falle: Multi-AZ (A) dient primär der Hochverfügbarkeit (Disaster Recovery). Bei Standard RDS ist die Standby-Instanz nicht einmal lesbar! Nur Read Replicas skalieren die Lese-Performance."
    },
    {
        "id": 24,
        "pillar": "Databases & In-Memory Caching",
        "question": "Eine DynamoDB-Tabelle für Benutzerprofile erlebt plötzliche Lesespitzen bei populären Spielen. Das Team möchte die Lese-Latenz von wenigen Millisekunden auf Mikrosekunden senken, ohne den Anwendungscode umfangreich umzuschreiben. Welcher Service löst das?",
        "options": {
            "A": "Amazon DynamoDB Accelerator (DAX)",
            "B": "Amazon CloudFront mit S3 Origin",
            "C": "Amazon Redshift Spectrum",
            "D": "Amazon EFS mit General Purpose Mode"
        },
        "correct": "A",
        "explanation": "DynamoDB Accelerator (DAX) ist ein vollständig verwalteter, hochverfügbarer In-Memory-Cache speziell für DynamoDB. Er reduziert Latenzen von Millisekunden auf Mikrosekunden und ist API-kompatibel (keine Code-Änderung an Abfragen nötig).",
        "trap": "Falle: CloudFront (B) cacht HTTP-Webinhalte, aber keine internen NoSQL-Datenbankabfragen."
    },
    {
        "id": 25,
        "pillar": "Databases & In-Memory Caching",
        "question": "Ein Buchmacher muss Finanzdaten für behördliche Audits in einer PostgreSQL-Datenbank speichern. Das System muss bei einem Hardwareausfall der Primärinstanz innerhalb von 60 Sekunden ohne Datenverlust automatisch auf eine Standby-Instanz umschalten. Welche Konfiguration ist zwingend erforderlich?",
        "options": {
            "A": "Ein täglicher automatisiertes Backup-Fenster.",
            "B": "Aktivierung von Amazon RDS Multi-AZ Deployment.",
            "C": "Ein Read Replica in einer anderen AWS-Region.",
            "D": "Manuelle DNS-Aktualisierung über Route 53."
        },
        "correct": "B",
        "explanation": "RDS Multi-AZ repliziert Daten synchron in eine Standby-Instanz in einer zweiten AZ. Bei einem Ausfall schaltet RDS automatisch (DNS Failover) in typischerweise 60–120 Sekunden ohne Datenverlust auf die Standby-Instanz um.",
        "trap": "Falle: Read Replicas (C) nutzen asynchrone Replikation; bei manuellem Failover kann es zu Datenverlust (Data Lag) kommen. Nur Multi-AZ bietet synchrones Failover."
    },
    {
        "id": 26,
        "pillar": "Databases & In-Memory Caching",
        "question": "Die Wettplattform hat unvorhersehbare Lastmuster: Manchmal 10 Stunden fast kein Traffic, dann plötzlich gigantische Lastspitzen. Das Team möchte eine relationale PostgreSQL-kompatible Datenbank nutzen, die Kapazitäten automatisch nach oben und unten anpasst und bei Inaktivität Kosten spart. Welche Datenbank ist optimal?",
        "options": {
            "A": "Amazon RDS for PostgreSQL Single-AZ mit Reserved Instances",
            "B": "Amazon Aurora Serverless v2",
            "C": "Amazon DynamoDB im Provisioned Mode",
            "D": "Self-hosted PostgreSQL auf Amazon EC2"
        },
        "correct": "B",
        "explanation": "Amazon Aurora Serverless v2 skaliert Rechen- und Speicherkapazitäten (in ACUs - Aurora Capacity Units) in Sekundenbruchteilen feingranular nach oben oder unten, perfekt für dynamische und unberechenbare Lastspitzen.",
        "trap": "Falle: Reserved Instances (A) bezahlen für feste 24/7 Kapazität, was bei stark schwankender Last Geld verschwendet. DynamoDB (C) ist NoSQL, nicht relational/PostgreSQL."
    },
    {
        "id": 27,
        "pillar": "Databases & In-Memory Caching",
        "question": "Jedes Mal, wenn ein neuer Wettschein in DynamoDB eingefügt wird, muss in Echtzeit eine Betrugsprüfung durch eine serverlose Funktion erfolgen. Welches Feature stellt die Änderungshistorie von DynamoDB-Einträgen als Event-Stream bereit?",
        "options": {
            "A": "DynamoDB Auto Scaling",
            "B": "Amazon DynamoDB Streams gekoppelt mit AWS Lambda",
            "C": "Amazon S3 Versioning",
            "D": "AWS CloudTrail Event History"
        },
        "correct": "B",
        "explanation": "DynamoDB Streams erfasst eine zeitlich geordnete Abfolge aller Änderungen (INSERT, MODIFY, REMOVE) auf Elementebene und kann direkt eine AWS Lambda-Funktion triggern (Event-driven Architecture).",
        "trap": "Falle: CloudTrail (D) erfasst Management-API-Aufrufe (wer hat die Tabelle gelöscht?), nicht aber operative Datensatz-Änderungen in der Tabelle selbst."
    },
    {
        "id": 28,
        "pillar": "Databases & In-Memory Caching",
        "question": "Eine Wett-Applikation muss Wettquoten global für Nutzer in Europa und Asien mit Lese- und Schreibzugriffen unter 10 Millisekunden bereitstellen. Schreibzugriffe in Frankfurt müssen sofort in Singapur sichtbar sein. Welche Datenbanklösung erfüllt diese globale Anforderung?",
        "options": {
            "A": "Amazon RDS Multi-AZ",
            "B": "Amazon DynamoDB Global Tables",
            "C": "Amazon S3 mit Cross-Region Replication",
            "D": "Amazon Redshift Multi-Cluster"
        },
        "correct": "B",
        "explanation": "DynamoDB Global Tables bietet voll verwaltete, multi-regionale Active-Active-Replikation mit Fast Local Read/Write Latency weltweit.",
        "trap": "Falle: RDS Multi-AZ (A) existiert nur innerhalb EINER einzigen Region (über mehrere AZs). Es ist keine globale Multi-Region-Lösung."
    },
    {
        "id": 29,
        "pillar": "Databases & In-Memory Caching",
        "question": "Ein Datenbankadministrator stellt fest, dass Amazon RDS for MySQL unter hoher Schreiblast leidet, weil die Festplatten-IOPS erschöpft sind. Der Speicher ist aktuell auf 100 GB General Purpose SSD (gp2) konfiguriert. Was ist die effektivste Maßnahme zur Steigerung der I/O-Performance?",
        "options": {
            "A": "Auf Provisioned IOPS SSD (io1 oder io2) oder General Purpose (gp3) mit dediziert zugewiesenen IOPS umstellen.",
            "B": "Die Datenbank auf Magnetic Storage (Standard) downgraden.",
            "C": "Ein Read Replica hinzufügen.",
            "D": "Den Port der Datenbank von 3306 auf 80 umstellen."
        },
        "correct": "A",
        "explanation": "gp2 bindet IOPS an die Volumegröße (3 IOPS pro GB). Durch Umstellung auf gp3 oder io2 können IOPS und Durchsatz unabhängig von der Speichergröße hochskaliert werden, um extreme Schreiblasten abzufedern.",
        "trap": "Falle: Read Replicas (C) helfen nur bei Leselast (SELECTs), nicht bei Schreibengpässen (INSERTs/UPDATEs) auf der Primär-Instanz."
    },
    {
        "id": 30,
        "pillar": "Databases & In-Memory Caching",
        "question": "Ein Entwicklerteam benötigt für eine temporäre Marketing-Aktion einen simplen In-Memory-Objekt-Cache, um HTML-Fragmente zu cachen. Es sind keine Replikation, keine Snapshots und keine komplexen Datentypen erforderlich. Das Budget ist minimal. Welcher Service passt am besten?",
        "options": {
            "A": "Amazon ElastiCache for Memcached",
            "B": "Amazon Aurora Multi-Master",
            "C": "Amazon Neptune Graph Database",
            "D": "AWS Snowball Edge"
        },
        "correct": "A",
        "explanation": "ElastiCache for Memcached ist ein reiner, hochgradig multithreaded Key-Value Cache. Für einfache Objekt-Caches ohne Bedarf an Replikation oder Persistenz ist Memcached einfacher und kosteneffizienter als Redis.",
        "trap": "Falle: Wenn die Prüfungsfrage nach 'Cluster Mode', 'Pub/Sub', 'Sorted Sets' oder 'High Availability Failover' fragt -> Redis. Fragt sie nach 'simple key-value object cache, multi-threaded' -> Memcached."
    },

    # ================= PILLAR 4: API GATEWAY, WEBSOCKETS & SERVERLESS (Q31-Q40) =================
    {
        "id": 31,
        "pillar": "API Gateway & Serverless",
        "question": "Eine mobile Sportwetten-App muss Live-Spielstände und Quoten im Sekundentakt an Hunderttausende Clients pushen, ohne dass Clients alle 2 Sekunden neue HTTP-Requests senden müssen. Welcher Service unterstützt bidirektionale Echtzeitkommunikation nativ?",
        "options": {
            "A": "Amazon API Gateway mit WebSocket APIs",
            "B": "Amazon API Gateway mit REST APIs",
            "C": "Application Load Balancer mit HTTP/1.0",
            "D": "AWS Simple Notification Service via E-Mail"
        },
        "correct": "A",
        "explanation": "API Gateway WebSocket APIs halten persistente Verbindungen zwischen Client und Server aufrecht und ermöglichen echten Server-Push in Echtzeit mit minimalem Netzwerk-Overhead.",
        "trap": "Falle: Standard REST APIs (B) unterstützen nur Request-Response-Modelle; Clients müssten ständiges Long-Polling betreiben, was Server und Netzwerk überlastet."
    },
    {
        "id": 32,
        "pillar": "API Gateway & Serverless",
        "question": "Um die Backend-Systeme vor Denial-of-Service-Angriffen und unkontrollierten Lastspitzen zu schützen, möchte der Architect die Anzahl der Anfragen pro Sekunde pro API-Key auf 500 Requests/s begrenzen. Welches Feature von API Gateway bietet dies?",
        "options": {
            "A": "Usage Plans und Throttling (Rate Limits & Burst Limits)",
            "B": "AWS Shield Advanced ohne Konfiguration",
            "C": "Amazon Route 53 Geolocation Routing",
            "D": "AWS Direct Connect"
        },
        "correct": "A",
        "explanation": "API Gateway Usage Plans ermöglichen die Definition von Throttling-Grenzwerten (Rate und Burst) auf API-Key- oder Methodenebene. Überschreitet ein Client das Limit, erhält er den HTTP Status Code 429 (Too Many Requests).",
        "trap": "Falle: AWS Shield (B) schützt vor Layer-3/4-DDoS-Angriffen, kann aber keine anwendungsspezifischen API-Key-Kontingente auf Anwendungsebene verwalten."
    },
    {
        "id": 33,
        "pillar": "API Gateway & Serverless",
        "question": "Eine AWS Lambda Funktion zur Quotenberechnung benötigt bei Kaltstarts (Cold Starts) 4 Sekunden zur Initialisierung von Machine-Learning-Bibliotheken. Während eines Live-Spiels ist diese Latenz inakzeptabel. Wie kann der Architect Kaltstarts komplett eliminieren?",
        "options": {
            "A": "Provisioned Concurrency für die Lambda-Funktion konfigurieren.",
            "B": "Den Speicher der Lambda-Funktion auf 128 MB reduzieren.",
            "C": "Die Lambda-Funktion in ein öffentliches Subnetz ohne NAT Gateway verschieben.",
            "D": "Die Funktion durch ein EC2-Bash-Skript ersetzen."
        },
        "correct": "A",
        "explanation": "Provisioned Concurrency hält eine definierte Anzahl von Ausführungsumgebungen initialisiert und dauerhaft bereit. Eingehende Anfragen werden sofort im zweistelligen Millisekundenbereich bedient – Kaltstarts entfallen komplett.",
        "trap": "Falle: Den Speicher auf 128 MB zu reduzieren (B) macht die Funktion noch langsamer, da Lambda CPU-Leistung proportional zum Speicher zuweist."
    },
    {
        "id": 34,
        "pillar": "API Gateway & Serverless",
        "question": "Eine Lambda-Funktion greift auf sensible Zugangsdaten für externe Buchmacher-APIs zu. Wo sollten diese Zugangsdaten gespeichert und automatisch rotiert werden?",
        "options": {
            "A": "Fest im Quellcode der Lambda-Funktion als Konstante (Hardcoded).",
            "B": "In einer öffentlichen Datei auf Amazon S3.",
            "C": "In AWS Secrets Manager mit aktivierter automatischer Rotation via Lambda.",
            "D": "Im Betriebssystem-Root-Verzeichnis der EC2-Instanz."
        },
        "correct": "C",
        "explanation": "AWS Secrets Manager speichert Datenbank-Passwörter, API-Keys und OAuth-Tokens sicher verschlüsselt mit AWS KMS und unterstützt automatisierte Rotation von Secrets ohne Downtime.",
        "trap": "Falle: AWS Systems Manager Parameter Store speichert zwar auch Strings, bietet aber keine native, vollautomatisierte Secrets-Rotation out-of-the-box wie Secrets Manager."
    },
    {
        "id": 35,
        "pillar": "API Gateway & Serverless",
        "question": "Wie kann ein Solutions Architect verhindern, dass eine Lambda-Funktion, die unkontrolliert skaliert, den Connection Pool einer nachgelagerten relationalen RDS-Datenbank lahmlegt?",
        "options": {
            "A": "Amazon RDS Proxy zwischen Lambda und der RDS-Datenbank implementieren und Reserved Concurrency auf der Lambda-Funktion einrichten.",
            "B": "Den RDS Instance-Typ auf t2.micro verkleinern.",
            "C": "Die Lambda-Funktion ohne Timeout-Begrenzung laufen lassen.",
            "D": "Die Datenbank-Verbindung in jedem Lambda-Aufruf neu aufbauen und nie schließen."
        },
        "correct": "A",
        "explanation": "Amazon RDS Proxy verwaltet einen geteilten Pool von Datenbank-Verbindungen und fängt Tausende gleichzeitige Lambda-Aufrufe ab. 'Reserved Concurrency' deckelt zusätzlich die maximale Anzahl paralleler Lambda-Instanzen.",
        "trap": "Falle: In Lambda Verbindungen bei jedem Aufruf neu zu öffnen (D), führt binnen Sekunden zum gefürchteten Fehler 'Too Many Connections'."
    },
    {
        "id": 36,
        "pillar": "API Gateway & Serverless",
        "question": "Ein API Gateway soll Anfragen für statische Quoten-Listen (die sich nur alle 30 Sekunden ändern) nicht jedes Mal an das Backend weiterleiten. Welche Lösung ist am kostengünstigsten und performantesten?",
        "options": {
            "A": "API Gateway Stage Caching mit einer TTL von 30 Sekunden aktivieren.",
            "B": "Eine EC2-Instanz vor das API Gateway schalten.",
            "C": "Die Anfragen in eine SQS Queue umleiten.",
            "D": "AWS Glue Crawler im 30-Sekunden-Takt ausführen."
        },
        "correct": "A",
        "explanation": "API Gateway bietet integriertes Stage Caching. Antworten werden für die definierte Time-to-Live (TTL, z.B. 30 Sekunden) zwischengespeichert. Nachfolgende Anfragen werden direkt aus dem Cache beantwortet.",
        "trap": "Falle: SQS (C) dient der Entkopplung von Schreibvorgängen, nicht dem Cachen von Leseabfragen."
    },
    {
        "id": 37,
        "pillar": "API Gateway & Serverless",
        "question": "Eine Microservices-Architektur nutzt AWS Lambda. Das Entwicklerteam möchte die Ausführungszeiten, Latenzen und Engpässe über mehrere Microservices und AWS-Dienste hinweg lückenlos visualisieren und analysieren. Welches Tool ist dafür gedacht?",
        "options": {
            "A": "AWS X-Ray",
            "B": "AWS Trusted Advisor",
            "C": "AWS Budgets",
            "D": "Amazon Macie"
        },
        "correct": "A",
        "explanation": "AWS X-Ray bietet verteiltes Tracing (Distributed Tracing). Es erstellt Service-Maps, visualisiert Latenzen über Servicegrenzen hinweg und deckt Bottlenecks in verteilten Architekturen auf.",
        "trap": "Falle: Trusted Advisor (B) gibt Empfehlungen zu Kosten, Sicherheit und Limits, trace-t aber keine Anwendungsanfragen. Macie (D) scannt S3 auf sensible personenbezogene Daten (PII)."
    },
    {
        "id": 38,
        "pillar": "API Gateway & Serverless",
        "question": "Welche Integrationsart in API Gateway ermöglicht es, Daten direkt ohne Zwischenschaltung einer Lambda-Funktion in eine Amazon SQS Queue oder DynamoDB-Tabelle zu schreiben?",
        "options": {
            "A": "AWS Service Integration (HTTP/Action)",
            "B": "Mock Integration",
            "C": "VPC Link zu einer On-Premises Firewall",
            "D": "Lambda Authorizer"
        },
        "correct": "A",
        "explanation": "API Gateway unterstützt direkte 'AWS Service Integrations'. Damit kann ein REST-Endpunkt ohne eine einzige Zeile Lambda-Code direkt Aktionen auf SQS (`SendMessage`) oder DynamoDB (`PutItem`) ausführen. Das spart Kosten und Latenz.",
        "trap": "Falle: Mock Integration (B) liefert statische Testantworten ohne Backend-Verbindung. Lambda Authorizer (D) dient nur der Authentifizierung/Autorisierung mit JWT."
    },
    {
        "id": 39,
        "pillar": "API Gateway & Serverless",
        "question": "Eine Lambda-Funktion in einer VPC muss auf Daten in Amazon S3 zugreifen, ohne dass der Datenverkehr das öffentliche Internet durchquert oder Kosten für ein NAT Gateway anfallen. Was sollte eingerichtet werden?",
        "options": {
            "A": "Ein VPC Gateway Endpoint für Amazon S3.",
            "B": "Ein Internet Gateway mit Route 0.0.0.0/0.",
            "C": "Eine AWS Direct Connect Standleitung.",
            "D": "Ein Software-VPN auf einer EC2-Instanz."
        },
        "correct": "A",
        "explanation": "VPC Gateway Endpoints für Amazon S3 (und DynamoDB) sind kostenlos und leiten Traffic direkt über das private AWS-Backbone-Netzwerk an S3 weiter, ohne NAT Gateway oder Internet-Verbindung.",
        "trap": "Falle: NAT Gateways kosten stündliche Grundgebühren plus Datenverarbeitungsgebühren. In der Prüfung ist für S3 und DynamoDB immer der kostenlose 'Gateway Endpoint' die Musterantwort!"
    },
    {
        "id": 40,
        "pillar": "API Gateway & Serverless",
        "question": "Ein Buchmacher-Startup möchte die API-Kosten drastisch senken. Die Anwendung benötigt einfache HTTP-Endpunkte mit JWT-Validierung und Anbindung an Lambda, benötigt aber keine fortgeschrittenen Funktionen wie WebSockets, API-Caching oder SOAP-Transformationen. Welcher API-Typ sollte gewählt werden?",
        "options": {
            "A": "HTTP APIs (Amazon API Gateway)",
            "B": "REST APIs (Amazon API Gateway)",
            "C": "Classic Load Balancer",
            "D": "Amazon SimpleDB"
        },
        "correct": "A",
        "explanation": "HTTP APIs sind bis zu 71% günstiger als REST APIs und bieten bis zu 60% geringere Latenz. Sie sind optimiert für moderne Serverless-Workloads mit nativer OpenID/OAuth/JWT-Autorisierung.",
        "trap": "Falle: REST APIs (B) bieten mehr Enterprise-Features (Request Validation, API Caching, WAF Integration, Usage Plans), sind aber deutlich teurer."
    },

    # ================= PILLAR 5: NETWORKING, SECURITY & DISASTER RECOVERY (Q41-Q50) =================
    {
        "id": 41,
        "pillar": "Networking & Security",
        "question": "Nutzer aus der Schweiz und Deutschland greifen auf die Wettplattform zu. Um gesetzliche Glücksspiel-Regulierungen einzuhalten, müssen Schweizer Nutzer zwingend auf Server in Zürich und deutsche Nutzer auf Server in Frankfurt geleitet werden. Welche Route 53 Routing Policy erzwingt dies?",
        "options": {
            "A": "Simple Routing",
            "B": "Geolocation Routing Policy",
            "C": "Weighted Routing Policy",
            "D": "Multivalue Answer Routing"
        },
        "correct": "B",
        "explanation": "Geolocation Routing routet DNS-Anfragen basierend auf dem tatsächlichen geografischen Standort des Nutzers (Land, Kontinent oder US-Bundesstaat). Perfekt zur Durchsetzung von Lizenzen und Compliance-Vorschriften.",
        "trap": "Falle: Geoproximity Routing routet nach geografischer Nähe zu Ressourcen (erfordert Route 53 Traffic Flow), während Geolocation strikt nach Benutzerherkunftsland trennt. Latency Routing (nicht in den Optionen) optimiert nach Millisekunden, garantiert aber keine Ländergrenzen."
    },
    {
        "id": 42,
        "pillar": "Networking & Security",
        "question": "Die primäre Region der Wettplattform ist Frankfurt (eu-central-1). Fällt diese Region komplett aus, muss Route 53 den gesamten Datenverkehr automatisch auf eine statische Fehler- und Wartungsseite in einem S3-Bucket in Irland (eu-west-1) umleiten. Welche Policy setzt dies um?",
        "options": {
            "A": "Failover Routing Policy mit Route 53 Health Checks",
            "B": "Latency Routing Policy ohne Health Checks",
            "C": "Broadcast Routing",
            "D": "Round Robin DNS auf Betriebssystem-Ebene"
        },
        "correct": "A",
        "explanation": "Failover Routing konfiguriert ein Primary/Secondary-Paar. Route 53 überwacht den Health Check des primären Endpunkts. Schlägt dieser fehl, schaltet Route 53 alle Anfragen automatisch auf die sekundäre Resource um.",
        "trap": "Falle: Simple Routing (oder Latency ohne Health Checks) kann keine Ausfälle erkennen und sendet weiterhin Traffic an tote Endpunkte."
    },
    {
        "id": 43,
        "pillar": "Networking & Security",
        "question": "Um betrügerische SQL-Injection-Angriffe und Cross-Site Scripting (XSS) auf die Wett-API abzuwehren, wo sollte AWS WAF bereitgestellt werden?",
        "options": {
            "A": "Direkt vor Amazon CloudFront, dem Application Load Balancer oder Amazon API Gateway.",
            "B": "Auf einer EC2 NAT-Instanz im privaten Subnetz.",
            "C": "Auf Amazon S3 Glacier Flexible Deep Archive.",
            "D": "In AWS IAM als Benutzerrichtlinie."
        },
        "correct": "A",
        "explanation": "AWS WAF kann nahtlos vor CloudFront (an der Edge), Application Load Balancern oder API Gateways geschaltet werden, um schadhaften HTTP-Verkehr mit Web ACLs und Managed Rule Sets abzublocken.",
        "trap": "Falle: WAF arbeitet auf Layer 7 (HTTP) und kann nicht auf NAT-Gateways, Routern oder EC2-Netzwerkkarten direkt als Softwarepaket installiert werden."
    },
    {
        "id": 44,
        "pillar": "Networking & Security",
        "question": "Ein Solutions Architect muss archivierte Wett-Transaktionen für 10 Jahre revisionssicher speichern. Gesetzliche Auflagen verbieten es strikt, dass diese Daten – selbst von einem AWS Root-Administrator – vor Ablauf der 10 Jahre gelöscht oder überschrieben werden können. Welche Lösung erfüllt diese Vorgabe?",
        "options": {
            "A": "S3 Bucket Policies mit `Deny s3:DeleteObject`",
            "B": "S3 Glacier Vault Lock mit einer WORM-Richtlinie (Write Once, Read Many) im Compliance Mode",
            "C": "EBS Volume Snapshots mit täglicher Löschung",
            "D": "AWS KMS Schlüssel deaktivieren"
        },
        "correct": "B",
        "explanation": "S3 Glacier Vault Lock ermöglicht das Sperren von Tresor-Richtlinien im 'Compliance Mode'. Einmal gesperrt, kann die Richtlinie von NIEMANDEM (nicht einmal vom AWS Account Root User oder dem AWS Support) geändert oder vor Ablauf der Frist gelöscht werden (echtes WORM).",
        "trap": "Falle: Bucket Policies (A) können vom Root-User oder berechtigten Admins jederzeit geändert oder aufgehoben werden und bieten keine unanfechtbare WORM-Compliance."
    },
    {
        "id": 45,
        "pillar": "Networking & Security",
        "question": "Ein Unternehmen betreibt Backend-EC2-Instanzen in privaten Subnetzen. Die Entwickler müssen sich zur Fehlerbehebung sicher per SSH/Terminal auf die Instanzen verbinden, ohne dass Bastion Hosts (Jump Hosts), öffentliche IPs oder offene Port-22-Inbound-Regeln in Security Groups existieren. Welche AWS-Lösung ist Best Practice?",
        "options": {
            "A": "AWS Systems Manager Session Manager (SSM)",
            "B": "Einen öffentlichen Bastion Host mit offenem Port 22 in ein öffentliches Subnetz stellen",
            "C": "Telnet über Port 23 aktivieren",
            "D": "Das Root-Passwort in die User-Data-Skripte schreiben"
        },
        "correct": "A",
        "explanation": "AWS Systems Manager Session Manager ermöglicht sicheren Konsolenzugriff per Browser oder AWS CLI über den installierten SSM Agent und HTTPS (Outbound Port 443). Es sind keine offenen Inbound-Ports (Port 22 geschlossen!), keine Bastion Hosts und keine öffentlichen IPs nötig.",
        "trap": "Falle: Bastion Hosts (B) waren die alte Lösung vor 2018, erfordern aber Pflege, Security-Patching und offene Ports. In modernen SAA-C03 Prüfungen ist 'SSM Session Manager' immer die korrekte Antwort für sicheren Serverzugriff."
    },
    {
        "id": 46,
        "pillar": "Networking & Security",
        "question": "Ein Security-Auditor stellt fest, dass Entwickler versehentlich S3-Buckets mit sensiblen Ausweiskopien öffentlich ins Internet gestellt haben. Welche AWS-Einstellung auf Account-Ebene verhindert dauerhaft und zentral, dass jemals ein S3-Bucket oder Objekt öffentlich freigegeben werden kann?",
        "options": {
            "A": "S3 Block Public Access auf Account-Ebene aktivieren",
            "B": "Alle VPC Internet Gateways löschen",
            "C": "CloudFront Origin Access Control (OAC) deaktivieren",
            "D": "IAM Root-Passwort ändern"
        },
        "correct": "A",
        "explanation": "Amazon S3 Block Public Access auf Account-Ebene überschreibt alle bestehenden und zukünftigen Bucket Policies und ACLs und blockiert jeglichen öffentlichen Zugriff zentral und unumstößlich.",
        "trap": "Falle: Das Löschen von Internet Gateways (B) bricht die gesamte Netzwerkinfrastruktur der VPCs ab, schützt aber keine globalen S3-Endpunkte außerhalb der VPC."
    },
    {
        "id": 47,
        "pillar": "Networking & Security",
        "question": "Wie funktioniert das Envelope Encryption (Umschlagverschlüsselung) Prinzip in AWS KMS, das zum Schutz von Datenbank-Backups und S3-Dateien eingesetzt wird?",
        "options": {
            "A": "KMS verschlüsselt alle Daten direkt im KMS-Speicher.",
            "B": "Ein Customer Master Key (KMS Key) verschlüsselt einen lokalen Plaintext Data Key (Datenschlüssel), und dieser Data Key verschlüsselt die eigentlichen Nutzdaten.",
            "C": "Daten werden per E-Mail in einem virtuellen Umschlag versendet.",
            "D": "Ein Passwort wird in einer Textdatei auf S3 abgelegt."
        },
        "correct": "B",
        "explanation": "Bei der Envelope Encryption verschlüsselt der KMS Key (Master Key) niemals die Gigabytes an Nutzdaten direkt (KMS hat ein Limit von 4 KB pro Request). Stattdessen generiert KMS einen Daten-Schlüssel (Data Key). Der Klartext-Data-Key verschlüsselt die Nutzdaten und wird danach aus dem Speicher gelöscht; nur der verschlüsselte Data Key wird neben den Daten gespeichert.",
        "trap": "Falle: KMS kann Daten über 4 KB nicht direkt verschlüsseln (A). Dafür ist immer Envelope Encryption mit Data Keys erforderlich."
    },
    {
        "id": 48,
        "pillar": "Networking & Security",
        "question": "Eine globale Sportwetten-App speichert Nutzer-Fotos und Wettbelege in einem S3-Bucket. Nutzer in Australien berichten über langsame Upload-Geschwindigkeiten nach Frankfurt. Wie kann der Upload über weite Distanzen beschleunigt werden, ohne den Bucket umzuziehen?",
        "options": {
            "A": "Amazon S3 Transfer Acceleration aktivieren",
            "B": "Amazon S3 Glacier Instant Retrieval nutzen",
            "C": "Die MTU-Größe des australischen WLAN-Routers anpassen",
            "D": "Den S3-Bucket in ein ZIP-Archiv umwandeln"
        },
        "correct": "A",
        "explanation": "S3 Transfer Acceleration nutzt das weltweite Netz der CloudFront Edge Locations. Der Upload des Nutzers wird am nächstgelegenen Edge Point ins optimierte, private AWS-Backbone-Netzwerk eingespeist und mit hoher Geschwindigkeit zum Ziel-Bucket geroutet.",
        "trap": "Falle: Glacier (B) ist eine Archiv-Speicherklasse für selten abgerufene Daten und beschleunigt keine Uploads."
    },
    {
        "id": 49,
        "pillar": "Networking & Security",
        "question": "Zwei VPCs in verschiedenen AWS-Regionen (Frankfurt und Irland) müssen sicher und mit geringer Latenz miteinander kommunizieren, um Wettergebnisse abzugleichen. Die Verbindung darf niemals über das öffentliche Internet laufen. Welche Lösung ist am einfachsten und performantesten?",
        "options": {
            "A": "Inter-Region VPC Peering",
            "B": "Ein Software-VPN über das öffentliche Internet aufbauen",
            "C": "Daten über öffentliche S3-Buckets austauschen",
            "D": "Einen Classic Load Balancer in beiden VPCs koppeln"
        },
        "correct": "A",
        "explanation": "Inter-Region VPC Peering verbindet VPCs über das private AWS-Backbone-Netzwerk ohne Single Point of Failure, ohne Verschlüsselungsengpässe und ohne den Datenverkehr über das öffentliche Internet zu leiten.",
        "trap": "Falle: Ein Software-VPN (B) hat Bandbreitenbegrenzungen, erhöht die Latenz und läuft über das unzuverlässige öffentliche Internet."
    },
    {
        "id": 50,
        "pillar": "Networking & Security",
        "question": "Um regulatorischen Vorschriften für Glücksspielanbieter zu genügen, muss jedes Mal, wenn ein Administrator eine AWS-Ressource ändert oder ein API-Aufruf erfolgt, dieser unveränderlich protokolliert werden. Welcher AWS-Dienst liefert diesen vollständigen Prüfpfad (Audit Trail)?",
        "options": {
            "A": "AWS CloudTrail mit aktivierter Log File Validation und Auslieferung in einen gesicherten S3-Bucket",
            "B": "Amazon CloudWatch Metrics",
            "C": "AWS X-Ray Tracing",
            "D": "AWS Cost Explorer"
        },
        "correct": "A",
        "explanation": "AWS CloudTrail zeichnet alle Account-Aktivitäten und API-Aufrufe (wer, wann, welche IP, welcher API-Call) lückenlos auf. 'Log File Validation' stellt kryptografisch sicher, dass Protokolldateien nicht manipuliert oder gelöscht wurden.",
        "trap": "Falle: CloudWatch (B) sammelt Leistungs-Metriken (CPU, RAM, Disk) und Anwendungslogs, ist aber kein Audit-Trail für API-Governance wie CloudTrail."
    }
]

# Export JSON
json_path = os.path.join(ep_dir, "ep01_50_mcqs_de.json")
with open(json_path, "w", encoding="utf-8") as f:
    json.dump(mcqs, f, indent=2, ensure_ascii=False)
print(f"Exported {len(mcqs)} MCQs to {json_path}")

# Export Markdown Test Dump
md_content = """# AWS Solutions Architect Associate (SAA-C03) – Real Exam Dump
## Thema: High-Throughput Real-Time Wettplattform & Event-Driven Architecture
**50 handverlesene Prüfungsfragen mit detaillierten deutschen Architekten-Erklärungen und Prüfungsfallen.**

---
"""

for item in mcqs:
    md_content += f"### Frage {item['id']}: [{item['pillar']}]\n"
    md_content += f"**Szenario:** {item['question']}\n\n"
    for opt, text in item['options'].items():
        md_content += f"- **({opt})** {text}\n"
    md_content += f"\n**Richtige Antwort: ({item['correct']})**\n\n"
    md_content += f"💡 **Die Architekten-Erklärung:**\n{item['explanation']}\n\n"
    md_content += f"⚠️ **Prüfungsfalle:**\n{item['trap']}\n\n"
    md_content += "---\n\n"

md_path = os.path.join(ep_dir, "ep01_50_mcqs_de.md")
with open(md_path, "w", encoding="utf-8") as f:
    f.write(md_content)
print(f"Exported readable markdown to {md_path}")

# Generate Interactive HTML Player
html_content = f"""<!DOCTYPE html>
<html lang="de">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>AWS SAA-C03 Masterclass: Live-Betting Platform & 50 Exam MCQs</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link href="https://fonts.googleapis.com/css2?family=Fira+Code:wght@400;600&family=Inter:wght@300;400;500;600;700;800&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #090d16;
      --card-bg: #121927;
      --card-border: #1e293b;
      --text: #f1f5f9;
      --text-muted: #94a3b8;
      --aws-orange: #FF9900;
      --aws-blue: #00A4E4;
      --success: #10B981;
      --danger: #EF4444;
      --accent: #8B5CF6;
    }}
    * {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{
      background: var(--bg);
      color: var(--text);
      font-family: 'Inter', system-ui, sans-serif;
      line-height: 1.6;
      padding-bottom: 60px;
    }}
    header {{
      background: #0d1424;
      border-bottom: 1px solid var(--card-border);
      padding: 24px 32px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      position: sticky;
      top: 0;
      z-index: 100;
    }}
    .logo-badge {{
      display: flex;
      align-items: center;
      gap: 16px;
    }}
    .badge-aws {{
      background: linear-gradient(135deg, #FF9900, #FF6600);
      color: #000;
      font-weight: 900;
      font-size: 18px;
      padding: 6px 14px;
      border-radius: 8px;
      letter-spacing: 1px;
    }}
    .header-title h1 {{ font-size: 20px; font-weight: 700; }}
    .header-title p {{ font-size: 13px; color: var(--text-muted); }}

    .nav-tabs {{
      display: flex;
      gap: 12px;
      background: #1e293b;
      padding: 4px;
      border-radius: 10px;
    }}
    .nav-btn {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      padding: 8px 18px;
      font-size: 14px;
      font-weight: 600;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s;
    }}
    .nav-btn.active {{
      background: var(--aws-orange);
      color: #000;
    }}

    .container {{
      max-width: 1400px;
      margin: 0 auto;
      padding: 28px 24px;
    }}

    /* DIAGRAM SECTION */
    .tab-content {{ display: none; }}
    .tab-content.active {{ display: block; }}

    .diagram-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      padding: 24px;
      margin-bottom: 30px;
    }}
    .diagram-frame {{
      width: 100%;
      height: 680px;
      border: none;
      border-radius: 12px;
      background: #0b0f19;
    }}

    /* QUIZ SECTION */
    .quiz-stats-bar {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      background: #111827;
      border: 1px solid var(--card-border);
      border-radius: 12px;
      padding: 16px 24px;
      margin-bottom: 24px;
    }}
    .stat-box {{ text-align: center; }}
    .stat-val {{ font-size: 24px; font-weight: 800; color: var(--aws-orange); }}
    .stat-lbl {{ font-size: 12px; color: var(--text-muted); text-transform: uppercase; }}

    .filter-bar {{
      display: flex;
      gap: 8px;
      flex-wrap: wrap;
      margin-bottom: 20px;
    }}
    .filter-btn {{
      background: #1e293b;
      color: var(--text-muted);
      border: 1px solid #334155;
      padding: 6px 14px;
      font-size: 12px;
      border-radius: 20px;
      cursor: pointer;
    }}
    .filter-btn.active {{
      background: var(--aws-blue);
      color: #fff;
      border-color: var(--aws-blue);
    }}

    .mcq-card {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 14px;
      padding: 24px;
      margin-bottom: 20px;
      transition: border-color 0.2s;
    }}
    .mcq-card:hover {{ border-color: #3b82f6; }}
    .mcq-header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }}
    .mcq-id {{
      background: #1e293b;
      color: var(--aws-orange);
      font-family: 'Fira Code', monospace;
      font-size: 12px;
      font-weight: 600;
      padding: 4px 10px;
      border-radius: 6px;
    }}
    .mcq-pillar {{
      font-size: 12px;
      color: #38bdf8;
      font-weight: 600;
    }}
    .mcq-question {{
      font-size: 15px;
      font-weight: 600;
      line-height: 1.5;
      margin-bottom: 18px;
      color: #f8fafc;
    }}

    .options-grid {{
      display: grid;
      gap: 10px;
      margin-bottom: 16px;
    }}
    .option-btn {{
      background: #172133;
      border: 1px solid #23314d;
      color: #cbd5e1;
      padding: 12px 16px;
      text-align: left;
      border-radius: 8px;
      font-size: 14px;
      cursor: pointer;
      display: flex;
      gap: 12px;
      align-items: flex-start;
      transition: all 0.15s;
    }}
    .option-btn:hover {{
      background: #1e2c45;
      border-color: #38bdf8;
    }}
    .opt-key {{
      background: #0f172a;
      border: 1px solid #334155;
      padding: 2px 8px;
      border-radius: 4px;
      font-weight: bold;
      font-size: 12px;
      color: #94a3b8;
    }}
    .option-btn.selected-correct {{
      background: rgba(16, 185, 129, 0.15);
      border-color: var(--success);
      color: #34d399;
    }}
    .option-btn.selected-wrong {{
      background: rgba(239, 68, 68, 0.15);
      border-color: var(--danger);
      color: #f87171;
    }}

    .explanation-box {{
      display: none;
      background: #0f172a;
      border-left: 4px solid var(--aws-orange);
      padding: 16px;
      border-radius: 0 8px 8px 0;
      margin-top: 14px;
    }}
    .explanation-box.show {{ display: block; }}
    .exp-title {{
      font-size: 13px;
      font-weight: 700;
      color: var(--aws-orange);
      margin-bottom: 6px;
    }}
    .exp-text {{ font-size: 13px; color: #cbd5e1; margin-bottom: 10px; }}
    .trap-alert {{
      background: rgba(239, 68, 68, 0.1);
      border: 1px solid rgba(239, 68, 68, 0.3);
      padding: 8px 12px;
      border-radius: 6px;
      font-size: 12px;
      color: #fca5a5;
    }}

    /* SCRIPT PODCAST VIEW */
    .script-container {{
      background: var(--card-bg);
      border: 1px solid var(--card-border);
      border-radius: 16px;
      padding: 32px;
      max-width: 900px;
      margin: 0 auto;
    }}
    .speaker-tag {{
      display: inline-block;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
      font-size: 12px;
      margin-bottom: 4px;
    }}
    .speaker-christoph {{ background: #0284c7; color: #fff; }}
    .speaker-katja {{ background: #7c3aed; color: #fff; }}
    .dialogue-turn {{
      margin-bottom: 24px;
      padding-bottom: 20px;
      border-bottom: 1px solid #1e293b;
    }}
    .dialogue-text {{ font-size: 15px; color: #e2e8f0; }}
  </style>
</head>
<body>

  <header>
    <div class="logo-badge">
      <span class="badge-aws">AWS</span>
      <div class="header-title">
        <h1>SAA-C03 Masterclass: High-Throughput Wettplattform</h1>
        <p>Real-Time Live Odds, SQS FIFO Decoupling & 50 Exam Dumps (German)</p>
      </div>
    </div>
    <div class="nav-tabs">
      <button class="nav-btn active" onclick="switchTab('tab-diagram')">1. Architektur-Diagramm</button>
      <button class="nav-btn" onclick="switchTab('tab-quiz')">2. 50 Exam MCQs</button>
      <button class="nav-btn" onclick="switchTab('tab-script')">3. Podcast Skript (Deutsch)</button>
    </div>
  </header>

  <div class="container">

    <!-- TAB 1: ARCHITECTURE DIAGRAM -->
    <div id="tab-diagram" class="tab-content active">
      <div class="diagram-card">
        <h2 style="font-size: 18px; margin-bottom: 14px; color: #38bdf8;">Enterprise Architektur: BetStream24 (Echtzeit-Wettplattform)</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 20px;">
          Interaktives Schema: Zeigt die Entkopplung von extremen Schreibspitzen via API Gateway & SQS FIFO, Sub-Millisekunden-Quoten via ElastiCache Redis und Zero-Loss ACID Transaktionen mit DynamoDB und Aurora Multi-AZ.
        </p>
        <iframe src="diagrams/betstream_architecture.svg" class="diagram-frame"></iframe>
      </div>
    </div>

    <!-- TAB 2: 50 REAL EXAM MCQS -->
    <div id="tab-quiz" class="tab-content">
      <div class="quiz-stats-bar">
        <div class="stat-box">
          <div class="stat-val" id="stat-total">50</div>
          <div class="stat-lbl">Gesamtfragen</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="stat-answered" style="color: #38bdf8;">0</div>
          <div class="stat-lbl">Beantwortet</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="stat-correct" style="color: #10B981;">0</div>
          <div class="stat-lbl">Richtig</div>
        </div>
        <div class="stat-box">
          <div class="stat-val" id="stat-score" style="color: #A855F7;">0%</div>
          <div class="stat-lbl">Erfolgsquote</div>
        </div>
      </div>

      <div class="filter-bar">
        <button class="filter-btn active" onclick="filterPillar('all')">Alle 5 Säulen</button>
        <button class="filter-btn" onclick="filterPillar('Compute')">Compute & HA (Q1-10)</button>
        <button class="filter-btn" onclick="filterPillar('Decoupling')">Decoupling & SQS (Q11-20)</button>
        <button class="filter-btn" onclick="filterPillar('Databases')">Databases & Cache (Q21-30)</button>
        <button class="filter-btn" onclick="filterPillar('API')">API Gateway & Serverless (Q31-40)</button>
        <button class="filter-btn" onclick="filterPillar('Networking')">Security & Recovery (Q41-50)</button>
      </div>

      <div id="mcq-list">
        <!-- Rendered via JS -->
      </div>
    </div>

    <!-- TAB 3: PODCAST SCRIPT -->
    <div id="tab-script" class="tab-content">
      <div class="script-container">
        <h2 style="margin-bottom: 8px;">Episode 01 Podcast Skript (Wortlaut)</h2>
        <p style="color: var(--text-muted); font-size: 14px; margin-bottom: 24px;">
          Lerne das authentische Fachvokabular für deutsche Cloud-Architektur-Vorstellungsgespräche.
        </p>
        <div id="script-body">
          <!-- Loaded from markdown or parsed -->
          <div class="dialogue-turn">
            <span class="speaker-tag speaker-christoph">Christoph (Senior Solutions Architect)</span>
            <div class="dialogue-text">Herzlich willkommen zum ersten Deep-Dive unserer AWS Solutions Architect Associate Masterclass! Heute schauen wir uns nicht einfach trockene Theorie an, sondern eine der anspruchsvollsten Architekturen überhaupt: Eine Echtzeit-Sportwetten-Plattform – nennen wir sie BetStream24. Katja, stell dir vor: 89. Minute im Champions-League-Finale. 2 Millionen gleichzeitige Nutzer, plötzlich gibt es Elfmeter! Was passiert in diesem Moment mit unserer Cloud-Infrastruktur?</div>
          </div>
          <div class="dialogue-turn">
            <span class="speaker-tag speaker-katja">Katja (Cloud Engineer)</span>
            <div class="dialogue-text">Im Grunde bricht die Hölle los! Hunderttausende Nutzer tippen innerhalb von 5 Sekunden auf „Tor“ oder „Kein Tor“. Das bedeutet: Gigantische Schreibspitzen, extreme Anforderungen an Sub-Millisekunden-Latenz für die Live-Quoten und vor allem: Kein einziger Cent und keine einzige Wette darf verloren gehen. Wenn das Backend jetzt Schluckauf hat, verliert der Buchmacher Millionen.</div>
          </div>
          <div class="dialogue-turn">
            <span class="speaker-tag speaker-christoph">Christoph (Senior Solutions Architect)</span>
            <div class="dialogue-text">Ganz genau. Und exakt dieses Szenario ist der absolute Traum für die SAA-C03 Prüfung! Denn AWS testet genau diese Kernprinzipien: Entkopplung (Decoupling), Zustandslosigkeit (Statelessness), In-Memory Caching und Multi-AZ Ausfallsicherheit. Gehen wir die Architektur schrittweise durch, bevor wir die 50 Prüfungsfragen knacken.</div>
          </div>
          <div class="dialogue-turn">
            <span class="speaker-tag speaker-katja">Katja (Cloud Engineer)</span>
            <div class="dialogue-text">Fangen wir ganz vorne an. Die Nutzer kommen über Mobile Apps und Webbrowser aus der gesamten DACH-Region. Wie routen wir die Anfragen optimal?</div>
          </div>
          <div class="dialogue-turn">
            <span class="speaker-tag speaker-christoph">Christoph (Senior Solutions Architect)</span>
            <div class="dialogue-text">An vorderster Front steht Amazon Route 53 mit einer Latency-based Routing Policy. Nutzer aus Frankfurt werden automatisch in die Region eu-central-1 geleitet, Nutzer aus Zürich oder Wien mit der geringsten Round-Trip-Time. Dahinter sitzt Amazon CloudFront zusammen mit AWS WAF (Web Application Firewall)...</div>
          </div>
        </div>
      </div>
    </div>

  </div>

  <script>
    const mcqsData = {json.dumps(mcqs, ensure_ascii=False)};
    let answeredCount = 0;
    let correctCount = 0;

    function switchTab(tabId) {{
      document.querySelectorAll('.tab-content').forEach(el => el.classList.remove('active'));
      document.querySelectorAll('.nav-btn').forEach(el => el.classList.remove('active'));
      document.getElementById(tabId).classList.add('active');
      event.target.classList.add('active');
    }}

    function renderMCQs(filter) {{
      const container = document.getElementById('mcq-list');
      container.innerHTML = '';

      mcqsData.forEach(item => {{
        if (filter !== 'all' && !item.pillar.toLowerCase().includes(filter.toLowerCase())) {{
          return;
        }}

        const card = document.createElement('div');
        card.className = 'mcq-card';
        card.id = 'card-' + item.id;

        let optionsHtml = '';
        for (const [key, text] of Object.entries(item.options)) {{
          optionsHtml += `
            <button class="option-btn" id="opt-${{item.id}}-${{key}}" onclick="selectOption(${{item.id}}, '${{key}}', '${{item.correct}}')">
              <span class="opt-key">${{key}}</span>
              <span>${{text}}</span>
            </button>
          `;
        }}

        card.innerHTML = `
          <div class="mcq-header">
            <span class="mcq-id">FRAGE ${{item.id}} / 50</span>
            <span class="mcq-pillar">${{item.pillar}}</span>
          </div>
          <div class="mcq-question">${{item.question}}</div>
          <div class="options-grid">${{optionsHtml}}</div>
          <div class="explanation-box" id="exp-${{item.id}}">
            <div class="exp-title">💡 DIE ARCHITEKTEN-ERKLÄRUNG:</div>
            <div class="exp-text">${{item.explanation}}</div>
            <div class="trap-alert">⚠️ ${{item.trap}}</div>
          </div>
        `;

        container.appendChild(card);
      }});
    }}

    function selectOption(id, selected, correct) {{
      const card = document.getElementById('card-' + id);
      if (card.dataset.answered) return;
      card.dataset.answered = 'true';

      answeredCount++;
      const isCorrect = (selected === correct);
      if (isCorrect) correctCount++;

      // Update button styles
      for (const opt of ['A', 'B', 'C', 'D']) {{
        const btn = document.getElementById(`opt-${{id}}-${{opt}}`);
        if (!btn) continue;
        btn.disabled = true;
        if (opt === correct) {{
          btn.classList.add('selected-correct');
        }} else if (opt === selected && !isCorrect) {{
          btn.classList.add('selected-wrong');
        }}
      }}

      // Show explanation
      const expBox = document.getElementById('exp-' + id);
      if (expBox) expBox.classList.add('show');

      // Update Stats
      document.getElementById('stat-answered').innerText = answeredCount;
      document.getElementById('stat-correct').innerText = correctCount;
      const score = Math.round((correctCount / answeredCount) * 100);
      document.getElementById('stat-score').innerText = score + '%';
    }}

    function filterPillar(cat) {{
      document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
      event.target.classList.add('active');
      renderMCQs(cat);
    }}

    // Initial render
    renderMCQs('all');
  </script>
</body>
</html>
"""

html_path = os.path.join(ep_dir, "aws_betting_app_masterclass.html")
with open(html_path, "w", encoding="utf-8") as f:
    f.write(html_content)
print(f"Interactive HTML dashboard generated at {html_path}")

