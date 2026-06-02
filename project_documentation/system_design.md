# DesignDesk — System Design Specifications & Architecture Document
**Academic Term**: Semester II Project  
**System Name**: DesignDesk Premium Architecture & Interior Design Studio Platform  
**Authors**: Project Development Team  
**Status**: Complete, Audit-Ready, and Production-Stabilized  

---

## Executive Summary
**DesignDesk** is a premium, full-stack collaborative platform designed to streamline interior architecture workflows, client-designer communication, financial ledger auditing, material inventory tracking, and dynamic contract execution. 

This document serves as the official **System Design Specification** detailing data flows, entity relationships, use cases, sequential activities, network topology, and module hierarchies to satisfy academic and engineering audit criteria.

---

## 1. 0th Level Data Flow Diagram (Context DFD)
The Context Diagram (Level 0 DFD) defines the boundaries of the DesignDesk ecosystem, illustrating the primary external entities (Admin/Designer, Authenticated Client, and Guest Explorer) and the net data flowing to and from the centralized platform.

```mermaid
graph TD
    %% Entities
    A["Designer / Administrator (Admin Role)"]
    B["Client Portal User (Client Role)"]
    C["Guest Explorer (Anonymous Role)"]
    
    %% Central System
    System["[Process 0.0] <br> DesignDesk Core Platform"]
    
    %% Flows - Admin
    A -->|"Project Creation, Financial Updates, Material Stock Curation"| System
    System -->|"Analytics Dashboard, Ledger Audits, System Event Logs"| A
    
    %% Flows - Client
    B -->|"Moodboard Interactivity, Agreement Review, Digital Execution"| System
    System -->|"Live Timelines, Dynamic Invoices, Master PDF Contracts"| B
    
    %% Flows - Guest
    C -->|"Interactive Portfolio Preview, Demo Navigation"| System
    System -->|"Guest UI Layouts, Sign-Up Call-to-Actions"| C

    %% Style classes
    classDef entity fill:#fcf8f2,stroke:#e47911,stroke-width:2px,color:#2d3748;
    classDef system fill:#f0f7fa,stroke:#00618a,stroke-width:2px,color:#2d3748,font-weight:bold;
    class A,B,C entity;
    class System system;
```

---

## 2. 1st Level Data Flow Diagram (Level 1 DFD)
The Level 1 DFD decomposes the core DesignDesk platform into functional subprocesses. It shows how data traverses authentication layers, project details, ledger trackers, inventory sheets, and rendering utilities, storing information in the centralized relational database.

```mermaid
graph TD
    %% Entities
    Admin["Designer (Admin)"]
    Client["Client (User)"]
    
    %% Processes
    P1["[Process 1.0] <br> Authentication & Profile Controller"]
    P2["[Process 2.0] <br> Project Timeline & Phase Sync"]
    P3["[Process 3.0] <br> Ledger & Balance Tracker"]
    P4["[Process 4.0] <br> Material Stock Ledger"]
    P5["[Process 5.0] <br> High-Fidelity PDF Exporter"]
    
    %% Data Stores
    D1[("[(DS1)] <br> Users Database")]
    D2[("[(DS2)] <br> Projects Database")]
    D3[("[(DS3)] <br> Payments Ledger DB")]
    D4[("[(DS4)] <br> Materials Inventory DB")]
    
    %% Connections - Auth
    Admin & Client -->|"Credentials / Profile Requests"| P1
    P1 <-->|"Read/Write Profile State"| D1
    P1 -->|"Authorized Session"| P2 & P3 & P4
    
    %% Connections - Projects
    Admin -->|"Update Progress, Change Deadlines"| P2
    P2 <-->|"Fetch/Save Active Milestones"| D2
    P2 -->|"Visual Timelines"| Client
    
    %% Connections - Payments
    Admin -->|"Record Client Payments"| P3
    P3 <-->|"Update Budgets & Balances"| D3
    D2 <-->|"Cross-reference Budget"| P3
    P3 -->|"Financial Ledger Views"| Client
    
    %% Connections - Materials
    Admin -->|"Curate Stock, Log Categories"| P4
    P4 <-->|"Read/Write Inventory Levels"| D4
    
    %% Connections - PDF
    Client & Admin -->|"Export Report / Invoice / Contract"| P5
    D2 & D3 -->|"Pull Live Metadata"| P5
    P5 -->|"Bespoke Audit-Ready PDF Document"| Client & Admin

    %% Styling
    classDef entity fill:#fcf8f2,stroke:#e47911,stroke-width:1px,color:#2d3748;
    classDef process fill:#f0f7fa,stroke:#00618a,stroke-width:1.5px,color:#2d3748;
    classDef store fill:#edf7ed,stroke:#2ecc71,stroke-width:2px,color:#2d3748;
    
    class Admin,Client entity;
    class P1,P2,P3,P4,P5 process;
    class D1,D2,D3,D4 store;
```

---

## 3. Entity Relationship Diagram (ERD)
The conceptual model represents the SQLite database schema. It details table attributes, primary/foreign key mappings, and relational multiplicities.

```mermaid
erDiagram
    USER ||--o{ PROJECT : manages
    PROJECT ||--o{ PAYMENT : records
    PROJECT ||--o{ MATERIAL_ITEM : allocates
    PROJECT ||--o{ MESSAGE : contains
    
    USER {
        int id PK
        string username "Unique"
        string password_hash
        string email
        string first_name
        string last_name
        string role "admin | user"
        datetime created_at
    }
    
    PROJECT {
        int id PK
        string name
        string client_name
        string designer_name
        string location
        float budget
        float amount_paid
        int progress "0 - 100%"
        string status "active | completed | review"
        datetime created_at
        datetime target_deadline
    }
    
    PAYMENT {
        int id PK
        int project_id FK
        float amount
        string payment_method "UPI | Bank | Cash"
        string notes
        datetime created_at
    }
    
    MATERIAL_ITEM {
        int id PK
        int project_id FK "Nullable (Global Stock)"
        string name
        float quantity
        string unit "sqft | pcs | bags"
        float unit_price
        string category "Teak Wood | Glass | Tiles"
        datetime updated_at
    }
    
    MESSAGE {
        int id PK
        int project_id FK
        string sender "admin | user"
        string message_text
        datetime timestamp
    }
```

---

## 4. Use Case Diagram
The Use Case model maps out features accessible to different actor roles: the interior **Designer (Admin)**, the **Client (User)**, and the unregistered **Guest Explorer**.

```mermaid
left-to-right direction
rect fill:#fafcfd, stroke:rgba(0,97,138,0.1), stroke-width:2px
    subgraph DesignDesk Platform Boundaries
        UC1((Login / Authenticate))
        UC2((View Personal Dashboard))
        UC3((Download Master Contract PDF))
        UC4((Interactive Moodboards))
        UC5((Submit New Project Request))
        
        UC6((Create Client Projects))
        UC7((Record Client Payments))
        UC8((Manage Material Inventory))
        UC9((Execute System Reports))
        
        UC10((Browse Interactive Demo Portfolio))
        UC11((Preview Sample Material stock))
        UC12((Trigger Dynamic UI CTAs))
    end
end

%% Actors
AdminActor["Designer (Admin)"]
ClientActor["Client (User)"]
GuestActor["Guest Explorer"]

%% Admin Associations
AdminActor --> UC1
AdminActor --> UC2
AdminActor --> UC6
AdminActor --> UC7
AdminActor --> UC8
AdminActor --> UC9

%% Client Associations
ClientActor --> UC1
ClientActor --> UC2
ClientActor --> UC3
ClientActor --> UC4
ClientActor --> UC5

%% Guest Associations
GuestActor --> UC10
GuestActor --> UC11
GuestActor --> UC12
GuestActor -.->|"Leads to Registration"| UC1

%% Styling
style UC1 fill:#fcf8f2,stroke:#e47911,stroke-width:1px
style UC2 fill:#fcf8f2,stroke:#e47911,stroke-width:1px
style UC3 fill:#fcf8f2,stroke:#e47911,stroke-width:1px
style UC4 fill:#fcf8f2,stroke:#e47911,stroke-width:1px
style UC5 fill:#fcf8f2,stroke:#e47911,stroke-width:1px
style UC6 fill:#f0f7fa,stroke:#00618a,stroke-width:1px
style UC7 fill:#f0f7fa,stroke:#00618a,stroke-width:1px
style UC8 fill:#f0f7fa,stroke:#00618a,stroke-width:1px
style UC9 fill:#f0f7fa,stroke:#00618a,stroke-width:1px
style UC10 fill:#f7fcf7,stroke:#2ecc71,stroke-width:1px
style UC11 fill:#f7fcf7,stroke:#2ecc71,stroke-width:1px
style UC12 fill:#f7fcf7,stroke:#2ecc71,stroke-width:1px
```

---

## 5. Activity Diagram
This activity diagram outlines the operational workflow for recording client payments, displaying dynamic financials in real-time, verifying balances, and auditing invoices.

```mermaid
stateDiagram-v2
    [*] --> OpenPaymentPanel : Designer Opens Record Payment
    OpenPaymentPanel --> FetchActiveProjects : Populate Project Dropdown
    FetchActiveProjects --> RenderDropdown : List Global Projects
    
    state "Interactive Live Financials Card" as LiveCardState {
        RenderDropdown --> ProjectSelected : Designer Selects Project
        ProjectSelected --> RetrieveProjectData : Read Budget, Amount Paid
        RetrieveProjectData --> CalculateOutstanding : Budget - Total Paid
        CalculateOutstanding --> DisplayCard : Toggle details-card to BLOCK
    }
    
    DisplayCard --> InputDetails : Designer fills Amount, Method & Notes
    InputDetails --> ValidateForm : Clicks "Record Transaction"
    
    state "Validation Checkpoint" as Validation {
        ValidateForm --> ProcessAPI : Validation Successful (Valid Number)
        ValidateForm --> ShowErrorToast : Validation Failed
        ShowErrorToast --> InputDetails
    }
    
    ProcessAPI --> UpdateDatabase : POST /api/payments
    UpdateDatabase --> RecalculateLedgers : Refresh active project object state
    RecalculateLedgers --> UpdateUIRealtime : Update financial cards, timelines
    UpdateUIRealtime --> [*] : Transaction Completed successfully
```

---

## 6. Sequence Diagram (High-Fidelity PDF Export)
This trace illustrates how the system compiles data models off-screen inside a hidden viewport window, performs rendering via `html2pdf.js`, downloads the file without layout shifts, and notifies studio leads.

```mermaid
sequenceDiagram
    autonumber
    actor Client as Client Browser
    participant UI as Dashboard View (DOM)
    participant Offscreen as Hidden Viewport Wrapper (zIndex: -9999)
    participant Lib as html2pdf.js Library
    participant Backend as Python Flask API Server
    participant DB as SQLite Relational Database

    Client->>UI: Click "Download Contract"
    UI->>Backend: GET /api/projects (Fetch latest details)
    Backend->>DB: Query project data
    DB-->>Backend: Return Budget, Progress & Timeline dates
    Backend-->>UI: Serve dynamic JSON response
    
    Note over UI,Offscreen: Begin off-screen compilation to avoid layout shifts
    UI->>Offscreen: Create element 'div' with position: fixed; zIndex: -9999
    UI->>Offscreen: Inject dynamic elements, gradient headers, seal stamps & signatures
    UI->>Lib: Call html2pdf().from(container).set(options)
    
    Note over Lib: Compile DOM bounding boxes inside active viewport
    Lib->>Lib: html2canvas() renders graphics at scale: 2
    Lib->>Lib: jsPDF() packages images into Master Document PDF
    Lib-->>Client: Save generated PDF locally to download folder
    
    UI->>UI: Remove hidden off-screen 'div' wrapper from DOM
    UI-->>Client: Display Toast Notification: "✅ Contract downloaded successfully!"
```

---

## 7. Deployment Diagram
The physical deployment architecture showing client devices connecting securely to the Python server, which communicates with the local filesystem and relational database.

```mermaid
graph TD
    %% Nodes
    subgraph Client Device Nodes
        ClientBrowser["Web Browser <br> (Client/Designer Frontend Viewport)"]
    end
    
    subgraph Localhost Web Server [Flask Runtime Node]
        WebServer["WSGI Local Server <br> (Python Flask application.py)"]
        FS["Static Filesystem <br> (HTML5, Vanilla CSS, script.js)"]
    end
    
    subgraph Persistent Relational Database Node
        SQLiteDB[("SQLite DB File <br> (designdesk.db)")]
    end
    
    %% Interconnections
    ClientBrowser <-->|"HTTP Requests / Static Assests (Port 3000)"| FS
    ClientBrowser <-->|"RESTful API Requests (Port 3000 / JSON)"| WebServer
    WebServer <-->|"SQLite Driver Queries"| SQLiteDB
    
    %% Styling
    classDef client fill:#fcf8f2,stroke:#e47911,stroke-width:2px,color:#2d3748;
    classDef server fill:#f0f7fa,stroke:#00618a,stroke-width:2px,color:#2d3748;
    classDef db fill:#edf7ed,stroke:#2ecc71,stroke-width:2px,color:#2d3748;
    
    class ClientBrowser client;
    class WebServer,FS server;
    class SQLiteDB db;
```

---

## 8. Module Hierarchy Diagram
This structural chart map decomposes files and endpoints into distinct presentation layers, client-side scripts, and backend service handlers.

```mermaid
graph TD
    %% Root
    Root["DesignDesk Architecture"]
    
    %% Frontend Module
    Frontend["[Client-Side Presentation Layer]"]
    Root --> Frontend
    Frontend --> P_Clients["clients.html <br> (Designer Client CRM Panel)"]
    Frontend --> P_Designer["designer.html <br> (Studio Administrator dashboard)"]
    Frontend --> P_Contracts["contracts.html <br> (Timeline & Signature documents)"]
    Frontend --> P_Moodboards["moodboards.html <br> (Dynamic Visual Curation boards)"]
    
    Frontend --> Controllers["[Frontend Controllers]"]
    Controllers --> JS["script.js <br> (Shared controller & event engine)"]
    Controllers --> CSS["style.css <br> (Core visual design stylesheet)"]
    Controllers --> LibPDF["html2pdf.bundle.min.js <br> (Client-side rendering engine)"]
    
    %% Backend Module
    Backend["[Backend RESTful API Layer]"]
    Root --> Backend
    Backend --> PythonApp["app.py <br> (Flask Web Application Server)"]
    PythonApp --> API_Auth["/api/auth <br> (Session registration & validation)"]
    PythonApp --> API_Proj["/api/projects <br> (Milestone schedules & progress sync)"]
    PythonApp --> API_Pay["/api/payments <br> (Financial logs & transaction audits)"]
    PythonApp --> API_Inv["/api/inventory <br> (Material stock ledgers & tracking)"]
    
    %% DB Module
    DB_Module["[SQLite Persistence Storage]"]
    Root --> DB_Module
    DB_Module --> DB_File["designdesk.db <br> (Relational tables & constraints)"]

    %% Styling
    classDef root fill:#fafcfd,stroke:#1a202c,stroke-width:2px,color:#1a202c;
    classDef f_mod fill:#fcf8f2,stroke:#e47911,stroke-width:1.5px,color:#2d3748;
    classDef b_mod fill:#f0f7fa,stroke:#00618a,stroke-width:1.5px,color:#2d3748;
    
    class Root root;
    class Frontend,P_Clients,P_Designer,P_Contracts,P_Moodboards,Controllers,JS,CSS,LibPDF f_mod;
    class Backend,PythonApp,API_Auth,API_Proj,API_Pay,API_Inv,DB_Module,DB_File b_mod;
```

---

## 9. System Site Map
The Site Map outlines the hierarchical navigation flow, pages, and interactive dashboards mapped out across client/designer roles.

```mermaid
graph TD
    %% Site Pages
    Landing["index.html <br> (Dynamic Landing Page)"]
    Auth["auth.html <br> (Studio Secure Sign-In / Register)"]
    
    %% Portals
    subgraph Designer Workspace Portal
        DesignerMain["designer.html <br> (Studio Lead Overview)"]
        ClientsCRM["clients.html <br> (Bespoke Client Accounts)"]
        Reports["reports.html <br> (Sales, Revenue & Analytics Panels)"]
    end
    
    subgraph Collaborating Client Portal
        ClientMain["client.html <br> (Active Client Dashboard)"]
        Contracts["contracts.html <br> (Schedules, Timeline & PDFs)"]
        Moodboards["moodboards.html <br> (Visual Curated Material boards)"]
    end
    
    %% Flows
    Landing --> Auth
    Auth -->|"Designer Role Session"| DesignerMain
    DesignerMain --> ClientsCRM
    DesignerMain --> Reports
    
    Auth -->|"Client Role Session"| ClientMain
    ClientMain --> Contracts
    ClientMain --> Moodboards
    
    %% Guest Flow
    Landing -->|"Guest Explorer Link"| ClientMain
    Note over ClientMain: Restricted read-only 'Guest Mode' loaded off-session

    %% Styling
    classDef main fill:#fcf8f2,stroke:#e47911,stroke-width:2px,color:#2d3748;
    classDef portal fill:#f0f7fa,stroke:#00618a,stroke-width:1.5px,color:#2d3748;
    
    class Landing,Auth main;
    class DesignerMain,ClientsCRM,Reports,ClientMain,Contracts,Moodboards portal;
```
