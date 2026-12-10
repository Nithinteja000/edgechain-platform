# EdgeChain Platform
### Secure Edge Computing with Blockchain Technology

---

## 1. Project Title
**EdgeChain Platform** — A Secure Edge Computing System with Blockchain-Based Task Verification using PBFT Consensus

---

## 2. Project Description

EdgeChain is a web-based platform that allows vehicles, drones, and IoT devices to offload heavy computational tasks to nearby edge servers securely. Every task processed is recorded immutably on a blockchain using PBFT (Practical Byzantine Fault Tolerance) consensus. The system ensures data privacy using Zero-Knowledge Proofs (ZKP) and Attribute-Based Encryption (ABE).

---

## 3. Tech Stack

| Component      | Technology              |
|----------------|-------------------------|
| Backend        | Django 4.2.7 (Python)   |
| Database       | MySQL 8.0               |
| Frontend       | Bootstrap 5, HTML/CSS   |
| Charts         | Chart.js                |
| Fonts & Icons  | Google Fonts, FontAwesome 6 |
| Python Version | 3.11.9                  |

---

## 4. Dependencies (requirements.txt)

```
django==4.2.7
mysqlclient==2.2.0
pillow==10.1.0
django-crispy-forms==2.1
crispy-bootstrap5==0.7
django-widget-tweaks==1.5.0
faker==20.1.0
numpy==1.26.2
pandas==2.1.3
```

---

## 5. Project Structure

```
edge_project/
└── edge_project/               ← Django Project Root (manage.py is HERE)
    ├── manage.py
    ├── generate_dataset.py
    ├── edge_project/           ← Config Folder
    │   ├── settings.py
    │   ├── urls.py
    │   └── wsgi.py
    ├── accounts/               ← User Authentication & RBAC
    ├── tasks/                  ← Task Offloading & Processing
    ├── blockchain/             ← Blockchain Ledger & PBFT
    ├── edge_nodes/             ← Edge Server Management
    ├── monitoring/             ← Dashboard & KPI Reports
    ├── microservices/          ← Container Orchestration
    ├── templates/              ← All HTML Templates
    │   ├── base.html
    │   ├── accounts/
    │   ├── tasks/
    │   ├── blockchain/
    │   ├── edge_nodes/
    │   ├── monitoring/
    │   └── microservices/
    └── static/
        ├── css/
        └── js/
```

---

## 6. Functional Requirements

### User Requirements

| ID | Requirement | Implementation |
|----|-------------|----------------|
| U1 | Task Offloading to Edge Server | tasks/views.py — auto-assigns lowest-load server |
| U2 | Secure Data Submission (ZKP, ABE, AES-256) | Task model with encryption fields + form |
| U3 | View Task Processing Status | task_list, task_detail, task_status_api views |
| U4 | Access Blockchain Verified Records | blockchain_ledger, block_detail views |
| U5 | Receive Performance Feedback | Latency, completion time shown in task_detail and KPI report |

### Admin Requirements

| ID | Requirement | Implementation |
|----|-------------|----------------|
| A1 | Authentication & RBAC | CustomUser model with role field, login redirects |
| A2 | Edge Node Resource Management | edge_nodes views — CPU, RAM, energy monitoring |
| A3 | Blockchain Network Management | pbft_dashboard, Block + PBFTConsensus models |
| A4 | Microservice Deployment | microservices views — start/stop, deployment logs |
| A5 | System Performance Monitoring | monitoring dashboard + kpi_report |

---

## 7. Database Tables (MySQL — edge_db)

| Table Name                      | Purpose                        |
|---------------------------------|--------------------------------|
| accounts_customuser             | User accounts and roles        |
| tasks_edgeserver                | Edge server info and load      |
| tasks_task                      | Task records and results       |
| blockchain_block                | Blockchain blocks and hashes   |
| blockchain_pbftconsensus        | PBFT voting records            |
| edge_nodes_edgenode             | Edge node performance data     |
| edge_nodes_resourceallocation   | CPU/RAM allocation records     |
| microservices_microservice      | Container service info         |
| microservices_deploymentlog     | Deployment activity logs       |
| monitoring_performancemetric    | System KPI metrics             |

---

## 8. Application URLs

| URL | View | Access |
|-----|------|--------|
| `/` | Home redirect | All |
| `/accounts/login/` | Login page | All |
| `/accounts/register/` | Register page | All |
| `/accounts/logout/` | Logout | Authenticated |
| `/accounts/profile/` | User profile | Authenticated |
| `/accounts/users/` | Manage all users | Admin only |
| `/tasks/` | Task list | Authenticated |
| `/tasks/submit/` | Submit new task | Authenticated |
| `/tasks/<id>/` | Task detail & result | Authenticated |
| `/tasks/<id>/status/` | Task status API (JSON) | Authenticated |
| `/blockchain/ledger/` | Blockchain ledger | Authenticated |
| `/blockchain/block/<id>/` | Block detail | Authenticated |
| `/blockchain/pbft/` | PBFT consensus dashboard | Admin only |
| `/edge-nodes/` | Edge node list | Admin only |
| `/edge-nodes/<id>/` | Node detail | Admin only |
| `/monitoring/dashboard/` | Main dashboard | Authenticated |
| `/monitoring/kpi/` | KPI report | Admin only |
| `/microservices/` | Microservices list | Admin only |
| `/microservices/<id>/` | Service detail | Admin only |
| `/microservices/<id>/toggle/` | Start/stop service | Admin only |

---

## 9. Login Credentials

### Admin Account
```
Username : admin
Password : admin123
```

### User Accounts
```
Username : user1    Password : user1234
Username : user2    Password : user1234
Username : user3    Password : user1234
Username : user4    Password : user1234
Username : user5    Password : user1234
```

---

## 10. Dataset Generated (generate_dataset.py)

| Data | Count |
|------|-------|
| Admin Users | 1 |
| Regular Users | 5 |
| Edge Servers | 4 |
| Edge Nodes | 6 |
| Tasks | 40 |
| Blockchain Blocks | ~35 |
| PBFT Consensus Records | ~35 |
| Microservices | 8 |
| Performance Metrics | 10 |

---

## 11. Setup & Run Commands

```bash
# Step 1 — Activate virtual environment (Windows)
venv\Scripts\activate

# Step 2 — Navigate to project root
cd edge_project

# Step 3 — Create MySQL Database
# Run in MySQL Workbench:
# CREATE DATABASE edge_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

# Step 4 — Create .env from .env.example and set your MySQL password
copy .env.example .env
# Edit .env and set DB_PASSWORD=your_password (and DJANGO_SECRET_KEY)

# Step 5 — Run migrations
python manage.py makemigrations accounts
python manage.py makemigrations tasks
python manage.py makemigrations blockchain
python manage.py makemigrations edge_nodes
python manage.py makemigrations monitoring
python manage.py makemigrations microservices
python manage.py migrate

# Step 6 — Generate sample data
python generate_dataset.py

# Step 7 — Start server
python manage.py runserver
```

---

## 12. How Task Processing Works (Flow)

```
User submits a Task
        ↓
Django assigns the nearest (lowest-load) Edge Server
        ↓
Task is saved to MySQL (status = processing)
        ↓
Latency is calculated (simulated: 5ms – 150ms)
        ↓
Task status updated to Completed in MySQL
        ↓
Django Signal triggers automatically
        ↓
SHA-256 Hash is calculated for the task data
        ↓
Blockchain Block is created and saved in MySQL
        ↓
PBFT Consensus record is saved (3/4 nodes agree)
        ↓
Result is visible on Dashboard, Task Detail,
Blockchain Ledger, and KPI Report
```

---

## 13. Security Features

| Feature | Description |
|---------|-------------|
| AES-256 | Symmetric encryption for task payload |
| RSA-2048 | Asymmetric encryption option |
| ECC-256 | Elliptic Curve Cryptography option |
| ZKP | Zero-Knowledge Proof — privacy-preserving verification |
| ABE | Attribute-Based Encryption — fine-grained access control |
| SHA-256 | Block hash for tamper detection |
| PBFT | Byzantine fault tolerance — consensus among nodes |
| Django Auth | Session-based authentication with RBAC |

---

## 14. Input Examples for Testing

### Example 1 — Autonomous Car Navigation
```
Title      : Autonomous Car Route Optimization 001
Type       : Navigation Computation
Priority   : Critical
Payload    : 12.5 MB
Encryption : AES-256
ZKP        : Enabled
ABE        : Enabled
```

### Example 2 — Traffic Camera Image Processing
```
Title      : Traffic Camera Image Analysis 045
Type       : Image Processing
Priority   : High
Payload    : 25.0 MB
Encryption : RSA-2048
ZKP        : Enabled
ABE        : Disabled
```

### Example 3 — IoT Sensor Data
```
Title      : IoT Sensor Data Processing 112
Type       : Sensor Data Processing
Priority   : Medium
Payload    : 2.5 MB
Encryption : ECC-256
ZKP        : Enabled
ABE        : Disabled
```

### Example 4 — ML Inference (Object Detection)
```
Title      : Pedestrian Detection ML Model 078
Type       : ML Inference
Priority   : High
Payload    : 45.0 MB
Encryption : AES-256
ZKP        : Enabled
ABE        : Enabled
```

### Example 5 — Video Surveillance
```
Title      : Highway Surveillance Video Stream 033
Type       : Video Streaming
Priority   : Critical
Payload    : 150.0 MB
Encryption : AES-256
ZKP        : Disabled
ABE        : Enabled
```

### Example 6 — Data Analysis
```
Title      : Daily Traffic Pattern Analysis 201
Type       : Data Analysis
Priority   : Low
Payload    : 8.0 MB
Encryption : RSA-2048
ZKP        : Disabled
ABE        : Disabled
```

---

## 15. Result After Task Submission

After submitting a task, the following result is shown:

```
Status          : Completed
Latency         : 45.23 ms
Edge Server     : EdgeServer-Alpha (Zone A - Downtown)
Encryption      : AES-256
ZKP             : Enabled
ABE             : Enabled
Blockchain Block: #15
Block Hash      : a3f9c2d1e8b74561...
PBFT Votes      : 3/4 Nodes Agreed
Consensus Time  : 87.5 ms
Verified        : Yes
```

---

## 16. Pages & What They Show

### Dashboard — `/monitoring/dashboard/`
- Total tasks, success rate, average latency
- Active edge nodes count
- Total blockchain blocks
- Average PBFT consensus time
- Task distribution chart (Doughnut)
- Recent tasks table
- Edge node status grid
- Recent blockchain blocks table

### Task Manager — `/tasks/`
- All tasks with status, priority, latency
- Filter by status

### Task Detail — `/tasks/<id>/`
- Full task information
- Encryption and security settings
- Linked blockchain block

### Blockchain Ledger — `/blockchain/ledger/`
- All blocks with hash, previous hash
- Verification status
- Validator node name

### Block Detail — `/blockchain/block/<id>/`
- Full hash and previous hash
- Task payload data
- PBFT consensus rounds and vote count

### PBFT Consensus — `/blockchain/pbft/`
- All consensus rounds
- Votes received vs total nodes
- Consensus time per round
- Success/failure statistics

### Edge Nodes — `/edge-nodes/`
- CPU usage, RAM usage per node
- Energy consumption
- Tasks processed count
- Uptime hours
- Node status (Active / Idle / Overloaded / Offline)

### KPI Report — `/monitoring/kpi/`
- Per-task latency comparison
- Encryption method used per task
- Node-wise performance metrics
- Energy efficiency stats

### Microservices — `/microservices/`
- Container name, version, replicas
- CPU and memory request/limits
- Start/Stop toggle
- Deployment logs

### Manage Users — `/accounts/users/`
- All registered users
- Role (Admin / User)
- Vehicle ID and Device Type
- Task count per user

---

## 17. Project Purpose

This project demonstrates:

1. **Edge Computing** — offloading computation from resource-constrained devices to edge servers
2. **Blockchain Security** — immutable and tamper-proof record keeping using SHA-256 hashing
3. **PBFT Consensus** — distributed agreement among edge nodes for transaction validation
4. **Privacy Techniques** — ZKP and ABE for secure and private data handling
5. **Real-world Application** — Smart cities, autonomous vehicles, industrial IoT, healthcare monitoring

---

## 18. Real World Use Cases

| Domain | Use Case |
|--------|----------|
| Smart Transportation | Autonomous car route computation |
| Surveillance | Traffic camera image analysis |
| Healthcare | Patient monitor sensor data processing |
| Industrial IoT | Factory sensor data analysis |
| Aerospace | Drone image capture and processing |
| Smart Cities | Traffic pattern analysis and optimization |

---

*EdgeChain Platform — Academic Research Project*
*Django + MySQL + Blockchain + PBFT Consensus*
