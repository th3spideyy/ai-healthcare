import os
import subprocess

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>MediCare AI Project Report</title>
<style>
  @page { size: A4; margin: 22mm 20mm 22mm 24mm; }
  body {
    font-family: 'Times New Roman', Times, serif;
    font-size: 12pt;
    line-height: 1.55;
    color: #111;
    margin: 0;
  }
  .page-break { page-break-after: always; }
  .center { text-align: center; }
  .title-main { font-size: 22pt; font-weight: bold; margin-top: 40px; margin-bottom: 24px; }
  h1.chapter { font-size: 16pt; font-weight: bold; text-align: center; margin-top: 10px; margin-bottom: 18px; }
  h2 { font-size: 13pt; font-weight: bold; color: #155c73; margin-top: 16px; margin-bottom: 6px; }
  p { text-align: justify; margin: 0 0 10px 0; }
  ul { margin: 6px 0 12px 22px; }
  li { margin-bottom: 6px; text-align: justify; }
  table { width: 100%; border-collapse: collapse; margin: 12px 0 18px 0; font-size: 10.5pt; }
  th, td { border: 1px solid #333; padding: 7px 9px; vertical-align: top; }
  th { background: #155c73; color: #fff; text-align: center; font-weight: bold; }
  tr:nth-child(even) td { background: #f4f9fa; }
  .fig { text-align: center; margin: 14px 0 18px 0; page-break-inside: avoid; }
  .fig img { max-width: 96%; max-height: 430px; border: 1px solid #dce9ef; border-radius: 6px; }
  .fig-cap { font-style: italic; font-size: 10.5pt; margin-top: 6px; }
</style>
</head>
<body>

<!-- TITLE PAGE -->
<div class="center">
  <div class="title-main">MediCare AI:<br>An Intelligent Healthcare Assistant Platform</div>
  <p class="center"><strong>Submitted to</strong></p>
  <p class="center" style="font-size:15pt;"><strong>International Institute of Professional Studies</strong><br>
  <strong>Devi Ahilya Vishwavidyalaya</strong><br>
  <strong>Indore, M.P.</strong></p>
  <p class="center"><strong>By</strong><br>
  <span style="font-size:14pt;"><strong>Aakash Evane (IT-2K23-01)</strong><br>
  <strong>Aditya Singh (IT-2K23-05)</strong></span><br>
  <strong>VII Semester</strong></p>
  <p class="center">In Partial fulfilment of the requirements for the award of the Degree in<br>
  <strong style="font-size:14pt;">Master of Technology (IT)</strong><br>
  <strong>[(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)]</strong></p>
  <p class="center" style="margin-top:24px;"><strong>Under the Supervision of</strong></p>
  <table>
    <tr><th>Faculty Guide</th><th>Institution</th></tr>
    <tr>
      <td class="center"><strong>Dr. Rupesh Sendre</strong><br>Project Guide</td>
      <td class="center">International Institute of Professional Studies<br>IIPS-DAVV, Indore (M.P.)</td>
    </tr>
  </table>
  <p class="center" style="font-size:14pt; margin-top:24px;"><strong>Year: 2026</strong></p>
</div>
<div class="page-break"></div>

<!-- DECLARATION -->
<h1 class="chapter">DECLARATION</h1>
<p>We hereby declare that the project entitled &ldquo;MediCare AI: An Intelligent Healthcare Assistant Platform&rdquo; which is submitted by us for the partial fulfilment of the requirement for the award of Master of Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] Semester VII to International Institute of Professional Studies, Devi Ahilya Vishwavidyalaya, Indore comprises of our own work and has not been submitted anywhere else and due acknowledgement has been made in text to all other material used.</p>
<br><br>
<p><strong>Signature of Students:</strong><br>1. Aakash Evane (IT-2K23-01)<br>2. Aditya Singh (IT-2K23-05)</p>
<p>Date: 01/12/2026<br>Place: Indore</p>
<div class="page-break"></div>

<!-- PROJECT APPROVAL SHEET -->
<h1 class="chapter">PROJECT APPROVAL SHEET</h1>
<p>It is to certify that we have examined the dissertation on &ldquo;MediCare AI: An Intelligent Healthcare Assistant Platform&rdquo;, submitted by Aakash Evane (IT-2K23-01) and Aditya Singh (IT-2K23-05) to the International Institute of Professional Studies, DAVV, Indore and hereby accord our approval of it as a study carried out and presented in a manner required for its acceptance in partial fulfillment for the award of the degree of &ldquo;Master of Technology (IT) [(B.Tech. - M.Tech.) (IT) Dual Degree (5 Yrs.)] VII Semester&rdquo;.</p>
<br><br>
<table>
  <tr><th>Internal Examiner</th><th>External Examiner</th></tr>
  <tr>
    <td>Signature: ______________________<br><br>Name: Dr. Rupesh Sendre<br><br>Date: __________________________</td>
    <td>Signature: ______________________<br><br>Name: __________________________<br><br>Date: __________________________</td>
  </tr>
</table>
<div class="page-break"></div>

<!-- ACKNOWLEDGEMENT -->
<h1 class="chapter">ACKNOWLEDGEMENT</h1>
<p>We have put in considerable effort into this project. However, it would not have been possible without the kind support and guidance of many individuals and our institution. We would like to extend our sincere thanks to all of them.</p>
<p>It is a pleasure to express our deepest gratitude to our project guide, <strong>Dr. Rupesh Sendre</strong>, for his valuable guidance, constructive feedback, and constant supervision throughout the design, development, and testing of MediCare AI.</p>
<p>We also extend our sincere thanks to the Director and all faculty members of the <strong>International Institute of Professional Studies (IIPS), Devi Ahilya Vishwavidyalaya, Indore, M.P.</strong>, for providing a supportive academic environment and encouraging us at every stage of our VII Semester project work.</p>
<p>Finally, we thank our parents, classmates, and friends for their constant encouragement and moral support. We sincerely regret any inadvertent omissions.</p>
<p><strong>Aakash Evane (IT-2K23-01)<br>Aditya Singh (IT-2K23-05)</strong><br>VII Semester, M.Tech. (IT) Dual Degree</p>
<div class="page-break"></div>

<!-- ABSTRACT -->
<h1 class="chapter">ABSTRACT</h1>
<p>Personal health management is often fragmented across paper laboratory reports, unorganized prescription schedules, and manual clinic appointment bookings. Patients frequently struggle to interpret dense medical terminology in diagnostic reports, miss daily medication doses, and lack a unified workspace to coordinate with healthcare specialists. MediCare AI is a full-stack, role-based AI Healthcare Assistant platform developed using FastAPI, SQLAlchemy (Async ORM), Alembic, SQLite/PostgreSQL, and Streamlit.</p>
<p>The platform provides three strictly separated role-based workspaces: Patient (ROLE_USER), Doctor (ROLE_DOCTOR), and Administrator (ROLE_ADMIN), enforced with Argon2id password hashing, HS256 JWT authentication, OWASP security headers, and rate limiting. Key modules include an 8-Step Patient Health Report workflow with domain-specific field validation and database persistence; a PDF Medical Report Analyzer featuring PII redaction (DPDP Act 2023 compliance), structured biomarker extraction, and a dedicated &ldquo;What AI Analyzed From This Patient Report&rdquo; interpretation section; an independent Medication Adherence Manager with per-medication Taken, Skip, and Upcoming controls and timestamped history logs; a complete Patient&ndash;Doctor Appointment and Visit Appointment system across 10 seeded medical specialists; and an emergency-aware RAG AI Health Chatbot.</p>
<div class="page-break"></div>

<!-- TOC, LIST OF FIGURES, LIST OF TABLES -->
<h1 class="chapter">TABLE OF CONTENTS</h1>
<table>
  <tr><th>Chapter</th><th>Topic / Title</th><th>Section</th></tr>
  <tr><td class="center">&mdash;</td><td>Declaration, Project Approval Sheet, Acknowledgement, Abstract</td><td class="center">Front Matter</td></tr>
  <tr><td class="center">1</td><td>Introduction (Domain, Problem Definition, Aim, Objectives, Goals, Benefits, Tech Stack)</td><td class="center">1.1&ndash;1.5</td></tr>
  <tr><td class="center">2</td><td>Analysis &amp; Feasibility (Existing vs Proposed System, Feasibility, SRS, Statistical Analysis)</td><td class="center">2.1&ndash;2.5</td></tr>
  <tr><td class="center">3</td><td>Project Planning (Project Scope, Document Plan, Team Structure, Gantt Chart)</td><td class="center">3.1&ndash;3.3</td></tr>
  <tr><td class="center">4</td><td>System Design (Architecture, Entities, Attributes, E-R Diagram, DFD, Use Cases)</td><td class="center">4.1&ndash;4.5</td></tr>
  <tr><td class="center">5</td><td>System Development Methodology (Iterative Enhancement Model)</td><td class="center">5.1</td></tr>
  <tr><td class="center">6</td><td>System Implementation (Environment, Coding Practices, Security &amp; RBAC, Core Modules)</td><td class="center">6.1&ndash;6.3</td></tr>
  <tr><td class="center">7</td><td>System Testing (Testing Strategy &amp; 127 Automated Test Cases)</td><td class="center">7.1&ndash;7.2</td></tr>
  <tr><td class="center">8</td><td>Output Forms &amp; Reports (Homepage &amp; Admin Database Dashboard Visuals)</td><td class="center">8.1&ndash;8.2</td></tr>
  <tr><td class="center">9</td><td>Limitations</td><td class="center">9.1</td></tr>
  <tr><td class="center">10</td><td>Conclusion</td><td class="center">10.1</td></tr>
  <tr><td class="center">&mdash;</td><td>Bibliography &amp; References, Appendix A (Demo Accounts)</td><td class="center">End Matter</td></tr>
</table>

<h1 class="chapter" style="font-size:14pt;">LIST OF FIGURES &amp; LIST OF TABLES</h1>
<table>
  <tr><th>Ref</th><th>Title</th><th>Chapter</th></tr>
  <tr><td class="center">Fig 4.1</td><td>High-Level System Architecture of MediCare AI</td><td class="center">Ch. 4</td></tr>
  <tr><td class="center">Fig 4.2</td><td>Entity-Relationship (E-R) Diagram of MediCare AI</td><td class="center">Ch. 4</td></tr>
  <tr><td class="center">Fig 4.3</td><td>Level-1 Data Flow Diagram (DFD) of MediCare AI</td><td class="center">Ch. 4</td></tr>
  <tr><td class="center">Fig 8.1</td><td>MediCare AI Homepage User Interface</td><td class="center">Ch. 8</td></tr>
  <tr><td class="center">Fig 8.2</td><td>MediCare AI Admin Database &amp; Governance Dashboard</td><td class="center">Ch. 8</td></tr>
  <tr><td class="center">Table 1.1</td><td>Technology Stack Summary</td><td class="center">Ch. 1</td></tr>
  <tr><td class="center">Table 3.1&ndash;3.2</td><td>Team Structure &amp; 12-Week Gantt Chart</td><td class="center">Ch. 3</td></tr>
  <tr><td class="center">Table 4.1</td><td>Core Database Entities &amp; Keys</td><td class="center">Ch. 4</td></tr>
  <tr><td class="center">Table 7.1</td><td>Automated &amp; Functional Test Cases (127 Passed)</td><td class="center">Ch. 7</td></tr>
  <tr><td class="center">Table A.1</td><td>Seeded Demo Accounts Summary</td><td class="center">Appendix A</td></tr>
</table>
<div class="page-break"></div>

<!-- CHAPTER 1 -->
<h1 class="chapter">CHAPTER 1<br>INTRODUCTION</h1>
<h2>1.1 Domain Context &amp; Background</h2>
<p>Healthcare information systems have evolved rapidly toward patient-centric digital platforms. However, everyday patients still face significant friction when trying to understand laboratory test results, track multi-drug medication schedules, and coordinate appointments with specialist doctors. MediCare AI is a unified, educational, and operational healthcare assistant platform for patients, doctors, and clinical administrators.</p>
<h2>1.2 Problem Definition</h2>
<p>Conventional personal health tools suffer from disconnected workflows: diagnostic PDFs remain static documents without plain-language explanations; multi-step patient intake forms often lose data or reset without database persistence; medication trackers apply bulk actions instead of per-medicine controls; and weak role separation exposes administrative controls to non-admin users.</p>
<h2>1.3 Aim &amp; Objectives</h2>
<ul>
  <li><strong>Centralized Clinical Workspace:</strong> Unify health reports, PDF lab analysis, medication tracking, appointments, and AI chat in one database-backed platform.</li>
  <li><strong>Strict Role-Based Access Control (RBAC):</strong> Enforce isolated interfaces and APIs for Admin, Doctor, and Patient roles.</li>
  <li><strong>Safe AI &amp; PDF Processing:</strong> Extract text from uploaded PDFs, redact PII per DPDP Act 2023, and present non-diagnostic educational insights.</li>
  <li><strong>Independent Medication Adherence:</strong> Provide independent Taken, Skip, and Upcoming actions for every medication with persistent audit logs.</li>
  <li><strong>End-to-End Appointment &amp; Visit Lifecycle:</strong> Support doctor discovery, slot conflict prevention, status transitions, and linked Visit records.</li>
</ul>
<h2>1.4 Project Goals &amp; Benefits</h2>
<p>MediCare AI empowers patients with understandable health summaries and questions to ask their doctors, streamlines appointment and visit management for physicians, and gives administrators real-time governance over users, doctors, patients, RAG knowledge documents, and security audit logs.</p>
<h2>1.5 Tools and Technologies (Tech Stack)</h2>
<table>
  <tr><th>Layer</th><th>Technology / Library</th><th>Purpose</th></tr>
  <tr><td>Frontend UI</td><td>Streamlit 1.67+, Custom CSS</td><td>Multi-page responsive workspace for Patient, Doctor &amp; Admin</td></tr>
  <tr><td>Backend API</td><td>FastAPI, Uvicorn, Pydantic v2</td><td>Asynchronous REST API v1 with standardized error envelopes</td></tr>
  <tr><td>Database &amp; ORM</td><td>SQLAlchemy 2.0 (Async), Alembic, SQLite / PostgreSQL</td><td>Relational persistence, migrations, and cascading deletes</td></tr>
  <tr><td>Security &amp; Auth</td><td>Argon2id (argon2-cffi), PyJWT (HS256), OWASP Headers</td><td>Password hashing, JWT sessions, RBAC, and rate limiting</td></tr>
  <tr><td>PDF &amp; AI Engine</td><td>pypdf, Groq LPU LLM, NumPy RAG</td><td>PDF extraction, PII redaction, biomarker parsing &amp; triage</td></tr>
  <tr><td>Testing</td><td>Pytest, FastAPI TestClient, Playwright</td><td>127 automated backend/API/DB tests &amp; UI verification</td></tr>
</table>
<div class="page-break"></div>

<!-- CHAPTER 2 -->
<h1 class="chapter">CHAPTER 2<br>ANALYSIS &amp; FEASIBILITY</h1>
<h2>2.1 Existing System &amp; Drawbacks</h2>
<p>In typical legacy or prototype healthcare portals, patient intake forms reset at the final step instead of persisting records, medication lists share a single global toggle button, login screens leak cached credentials, and admin panels are merely hidden in the UI rather than protected at the API layer.</p>
<h2>2.2 Proposed System (MediCare AI)</h2>
<p>MediCare AI resolves these limitations with a true three-tier architecture backed by a relational database (12 tables), strict server-side RBAC, per-step validated 8-step health reports, independent per-medication adherence controls, real-time doctor slot conflict checking, and structured AI report analysis.</p>
<h2>2.3 Feasibility Study</h2>
<ul>
  <li><strong>Technical Feasibility:</strong> Built on mature Python ecosystems (FastAPI + SQLAlchemy + Streamlit) with zero proprietary lock-in and seamless SQLite/PostgreSQL portability.</li>
  <li><strong>Economic Feasibility:</strong> Uses open-source frameworks and local SQLite/Alembic tooling, requiring zero licensing cost for academic deployment.</li>
  <li><strong>Behavioral Feasibility:</strong> Clean card-based UI, clear status badges, Indian phone/date validations, and non-diagnostic disclaimers ensure high usability.</li>
</ul>
<h2>2.4 Software Requirement Specifications (SRS)</h2>
<ul>
  <li><strong>Inputs:</strong> User credentials, 8-step patient health intake fields, PDF lab reports (&le;10 MB), medication schedules, and appointment bookings.</li>
  <li><strong>Outputs:</strong> JWT tokens, saved health reports, structured laboratory parameter tables, &ldquo;What AI Analyzed From This Patient Report&rdquo; summaries, medication adherence logs, and admin audit tables.</li>
  <li><strong>Functional Requirements:</strong> Auth &amp; RBAC (FR-01), AI Chat &amp; Triage (FR-03), PDF Extraction &amp; PII Redaction (FR-05), Independent Medication Tracking (FR-06), Appointments &amp; Visits (FR-07), Admin Governance (FR-08).</li>
  <li><strong>Non-Functional Requirements:</strong> OWASP Headers, Argon2id hashing, DPDP Act 2023 PII redaction &amp; erasure, &lt;2s PDF parsing, and responsive desktop/mobile layout.</li>
</ul>
<h2>2.5 User Survey &amp; Statistical Analysis</h2>
<p>A requirement survey conducted among 25 college students and faculty members at IIPS-DAVV indicated that 88% found raw lab reports difficult to interpret without reference explanations, 84% preferred per-medicine daily tracking buttons over a single list toggle, and 96% emphasized strict privacy between patient, doctor, and administrator views.</p>
<div class="page-break"></div>

<!-- CHAPTER 3 -->
<h1 class="chapter">CHAPTER 3<br>PROJECT PLANNING</h1>
<h2>3.1 Project Scope &amp; Document Plan</h2>
<p>The project scope encompasses end-to-end full-stack engineering of MediCare AI, database schema design and Alembic migrations, demo data seeding (1 Admin, 10 Doctors, 10 Patients), automated pytest verification, and preparation of this formal IIPS-DAVV dissertation.</p>
<h2>3.2 Team Structure</h2>
<table>
  <tr><th>Member</th><th>Roll No.</th><th>Primary Responsibilities</th></tr>
  <tr><td>Aakash Evane</td><td class="center">IT-2K23-01</td><td>Backend FastAPI Architecture, Database Models, Alembic Migrations, RBAC Security, AI &amp; PDF Pipeline</td></tr>
  <tr><td>Aditya Singh</td><td class="center">IT-2K23-05</td><td>Streamlit Frontend UI/UX, 8-Step Report Validation, Medication &amp; Appointment Workflows, QA Testing</td></tr>
  <tr><td>Dr. Rupesh Sendre</td><td class="center">Faculty Guide</td><td>Project Supervision, Clinical Safety Review, Architectural &amp; Academic Evaluation</td></tr>
</table>
<h2>3.3 Project Gantt Chart (12-Week Schedule)</h2>
<table>
  <tr><th>Phase</th><th>Task Description</th><th>W1&ndash;3</th><th>W4&ndash;6</th><th>W7&ndash;9</th><th>W10&ndash;12</th></tr>
  <tr><td class="center">Phase 1</td><td>Requirement Analysis, SRS &amp; DB Schema Design</td><td class="center">&#9608;&#9608;&#9608;&#9608;</td><td></td><td></td><td></td></tr>
  <tr><td class="center">Phase 2</td><td>FastAPI Auth, RBAC, Models &amp; Seed Script</td><td></td><td class="center">&#9608;&#9608;&#9608;&#9608;</td><td></td><td></td></tr>
  <tr><td class="center">Phase 3</td><td>8-Step Report, PDF AI Analysis, Meds &amp; Appts</td><td></td><td></td><td class="center">&#9608;&#9608;&#9608;&#9608;</td><td></td></tr>
  <tr><td class="center">Phase 4</td><td>UI Polish, 127 Pytest Cases &amp; Documentation</td><td></td><td></td><td></td><td class="center">&#9608;&#9608;&#9608;&#9608;</td></tr>
</table>
<div class="page-break"></div>

<!-- CHAPTER 4 -->
<h1 class="chapter">CHAPTER 4<br>SYSTEM DESIGN</h1>
<h2>4.1 High-Level Architecture</h2>
<p>MediCare AI follows a clean, layered architecture separating the Streamlit presentation layer, the FastAPI REST API &amp; security middleware layer, the asynchronous AI/PDF processing services, and the SQLAlchemy relational persistence layer.</p>
<div class="fig">
  <img src="report_assets/architecture_diagram.png" alt="High-Level System Architecture">
  <div class="fig-cap">Fig 4.1: High-Level System Architecture of MediCare AI</div>
</div>
<h2>4.2 Logical Design &mdash; Core Entities, Attributes &amp; Relationships</h2>
<table>
  <tr><th>Entity (Table)</th><th>PK</th><th>Key Attributes &amp; Foreign Keys</th></tr>
  <tr><td>users</td><td class="center">id</td><td>username (UK), email (UK), password_hash, role (ROLE_USER/DOCTOR/ADMIN), is_active</td></tr>
  <tr><td>user_profiles</td><td class="center">id</td><td>user_id (FK), patient_code (UK), full_name, phone, dob, gender, blood_group</td></tr>
  <tr><td>doctor_profiles</td><td class="center">id</td><td>user_id (FK), doctor_code (UK), specialization, qualification, fee, availability</td></tr>
  <tr><td>patient_health_reports</td><td class="center">id</td><td>user_id (FK), patient_name, step_1_basic .. step_8_consent (JSON)</td></tr>
  <tr><td>medical_reports</td><td class="center">id</td><td>user_id (FK), file_name, parsed_parameters, ai_analysis_structured (JSON)</td></tr>
  <tr><td>medications</td><td class="center">id</td><td>user_id (FK), medication_name, dosage, scheduled_time, today_status, last_action_at</td></tr>
  <tr><td>medication_logs</td><td class="center">id</td><td>medication_id (FK), user_id (FK), log_date, status, action_timestamp</td></tr>
  <tr><td>appointments</td><td class="center">id</td><td>user_id (FK), doctor_id (FK), doctor_name, appointment_datetime, status</td></tr>
  <tr><td>visits</td><td class="center">id</td><td>appointment_id (FK, UK), patient_id, doctor_id, chief_complaint, diagnosis_notes</td></tr>
  <tr><td>audit_logs</td><td class="center">id</td><td>user_id (FK), action, status, ip_address, timestamp</td></tr>
</table>
<div class="fig">
  <img src="report_assets/er_diagram.png" alt="ER Diagram">
  <div class="fig-cap">Fig 4.2: Entity-Relationship (E-R) Diagram of MediCare AI</div>
</div>
<div class="fig">
  <img src="report_assets/dfd_diagram.png" alt="DFD Diagram">
  <div class="fig-cap">Fig 4.3: Level-1 Data Flow Diagram (DFD) of MediCare AI</div>
</div>
<div class="page-break"></div>

<!-- CHAPTER 5 & 6 -->
<h1 class="chapter">CHAPTER 5<br>SYSTEM DEVELOPMENT METHODOLOGY</h1>
<h2>5.1 The Iterative Enhancement Model</h2>
<p>We adopted the Iterative Enhancement Model to evolve MediCare AI across three structured builds:</p>
<ul>
  <li><strong>Build 1 &mdash; Database &amp; RBAC Foundation:</strong> Upgraded SQLAlchemy models, created Alembic migration 7189460b8f70, implemented Argon2id + JWT username/email login, and enforced strict ROLE_ADMIN / ROLE_DOCTOR / ROLE_USER separation.</li>
  <li><strong>Build 2 &mdash; Clinical Workflows &amp; AI Engine:</strong> Implemented 8-step Health Report persistence, corrupted/empty PDF rejection, structured AI report analysis, independent 3-button Medication cards with history logs, and Doctor&ndash;Patient Appointments with Visit sync.</li>
  <li><strong>Build 3 &mdash; Demo Seeding, UI Polish &amp; QA:</strong> Created deterministic seed data (Admin, 10 Doctors, 10 Patients), refined CSS hover/focus transitions, and validated 127 automated tests.</li>
</ul>

<h1 class="chapter" style="margin-top:24px;">CHAPTER 6<br>SYSTEM IMPLEMENTATION</h1>
<h2>6.1 Development Environment &amp; Coding Practices</h2>
<p>The project was developed in Python 3.11/3.15 using FastAPI, SQLAlchemy 2.0 AsyncSession, Alembic, and Streamlit, maintaining clean separation across endpoints, repositories, schemas, services, and frontend views.</p>
<h2>6.2 Security, RBAC &amp; Privacy Implementation</h2>
<ul>
  <li><strong>Password &amp; Token Security:</strong> Argon2id password hashing and HS256 JWT signing; no credentials or hashes are exposed in API responses or UIs.</li>
  <li><strong>Strict RBAC Enforcement:</strong> Both frontend auth_guard.py (403 Access Denied) and backend deps.py block Patients and Doctors from administrative routes.</li>
  <li><strong>PII Redaction &amp; DPDP Act 2023:</strong> Redacts names, phone numbers, emails, addresses, and MRNs before AI summarization.</li>
</ul>
<div class="page-break"></div>

<!-- CHAPTER 7 -->
<h1 class="chapter">CHAPTER 7<br>SYSTEM TESTING</h1>
<h2>7.1 Testing Strategy &amp; Automated Test Cases (127 Passed, 0 Failed)</h2>
<p>Comprehensive Unit, Integration, Black Box, White Box, and live UI verification was performed across all modules.</p>
<table>
  <tr><th>S.No.</th><th>Feature Tested</th><th>Input / Action</th><th>Expected Output</th><th>Status</th></tr>
  <tr><td class="center">1</td><td>Admin, Doctor &amp; Patient Login</td><td>POST /auth/login with admin/admin123, Doctor &amp; Patient creds</td><td>200 OK with role-specific JWT; invalid password &rarr; 401</td><td class="center">Pass</td></tr>
  <tr><td class="center">2</td><td>RBAC Route Protection</td><td>Patient/Doctor requests GET /api/v1/admin/*</td><td>403 Forbidden on backend; Access Denied on UI</td><td class="center">Pass</td></tr>
  <tr><td class="center">3</td><td>8-Step Health Report</td><td>POST /reports/health-profile with 8 validated steps</td><td>201 Created; persisted in DB across refresh/login</td><td class="center">Pass</td></tr>
  <tr><td class="center">4</td><td>Corrupted &amp; Empty PDF</td><td>Upload corrupted binary or 0-byte PDF</td><td>400 Bad Request with clear error message</td><td class="center">Pass</td></tr>
  <tr><td class="center">5</td><td>AI Report Analysis</td><td>Upload lab PDF with Haemoglobin &amp; LDL values</td><td>201 Created with structured normal &amp; attention findings</td><td class="center">Pass</td></tr>
  <tr><td class="center">6</td><td>Independent Med Buttons</td><td>Mark Med 1 Taken, Med 2 Skipped, Med 3 Upcoming</td><td>Each updates independently &amp; logs to medication_logs</td><td class="center">Pass</td></tr>
  <tr><td class="center">7</td><td>Appointment Slot Conflict</td><td>Book same doctor + datetime twice</td><td>First returns 201 Pending; duplicate returns 409 Conflict</td><td class="center">Pass</td></tr>
  <tr><td class="center">8</td><td>Doctor Visit Workflow</td><td>Doctor confirms &amp; completes appointment</td><td>Appointment &amp; linked Visit both update to Completed</td><td class="center">Pass</td></tr>
</table>
<div class="page-break"></div>

<!-- CHAPTER 8 -->
<h1 class="chapter">CHAPTER 8<br>OUTPUT FORMS AND REPORTS</h1>
<h2>8.1 MediCare AI Homepage</h2>
<p>The Homepage welcomes users with a calm healthcare design system, clear navigation (Home, Features, Dashboard, About, Contact, Login/Get Started), and an overview of the four core modules: AI Chatbot, Medical Report Assistant, Medication Manager, and Appointment Manager.</p>
<div class="fig">
  <img src="report_assets/homepage.png" alt="MediCare AI Homepage">
  <div class="fig-cap">Fig 8.1: MediCare AI Homepage User Interface</div>
</div>
<h2>8.2 Admin Database &amp; Governance Dashboard</h2>
<p>Accessible strictly to authenticated administrators (ROLE_ADMIN), the Admin Dashboard displays live database metrics (total registered users, active users, knowledge base documents, assistant interactions), recent system activity, user management accounts, Doctors Directory (10 specialists), Patients Directory (10 patients), All Appointments, RAG Knowledge Ingestion, and Security Audit Logs.</p>
<div class="fig">
  <img src="report_assets/admin_dashboard.png" alt="MediCare AI Admin Dashboard">
  <div class="fig-cap">Fig 8.2: MediCare AI Admin Database &amp; Governance Dashboard</div>
</div>
<div class="page-break"></div>

<!-- CHAPTER 9, 10, BIBLIOGRAPHY & APPENDIX -->
<h1 class="chapter">CHAPTER 9<br>LIMITATIONS</h1>
<ul>
  <li><strong>Educational &amp; Non-Diagnostic Scope:</strong> AI-generated report summaries and chat responses are strictly informational and cannot replace clinical evaluation by a licensed physician.</li>
  <li><strong>Scanned Image PDFs (OCR):</strong> Text extraction relies on embedded PDF text layers via pypdf/PyMuPDF; image-only scanned PDFs require external OCR.</li>
  <li><strong>External LLM Key Dependency:</strong> Live narrative enrichment via Groq requires a valid GROQ_API_KEY in .env; when absent, deterministic rule-based summaries are used.</li>
</ul>

<h1 class="chapter" style="margin-top:24px;">CHAPTER 10<br>CONCLUSION</h1>
<p>MediCare AI successfully demonstrates how modern asynchronous web APIs, relational database engineering, strict role-based security, and safety-guardrailed AI can be combined into a practical healthcare assistant platform. By resolving form persistence gaps, enforcing strict separation between Admin, Doctor, and Patient workspaces, providing independent per-medication adherence controls, and delivering structured PDF report analysis, the system fulfills all academic and functional objectives for our VII Semester project.</p>

<h1 class="chapter" style="margin-top:24px;">BIBLIOGRAPHY AND REFERENCES</h1>
<ul>
  <li>FastAPI Official Documentation: Sebasti&aacute;n Ram&iacute;rez (https://fastapi.tiangolo.com/)</li>
  <li>SQLAlchemy 2.0 Asynchronous ORM Documentation (https://docs.sqlalchemy.org/)</li>
  <li>Alembic Database Migrations Documentation (https://alembic.sqlalchemy.org/)</li>
  <li>Streamlit Documentation (https://docs.streamlit.io/)</li>
  <li>Groq LPU Inference API Documentation (https://console.groq.com/docs)</li>
  <li>Digital Personal Data Protection (DPDP) Act, 2023 &mdash; Government of India</li>
  <li>OWASP Application Security Verification Standard (ASVS) (https://owasp.org/)</li>
</ul>

<h2>APPENDIX A: DEMO ACCOUNTS SUMMARY</h2>
<table>
  <tr><th>Role</th><th>Identifier / Username</th><th>Password</th><th>Notes</th></tr>
  <tr><td>Administrator</td><td>admin (or admin@medicare.ai)</td><td class="center">admin123</td><td>Full Admin Dashboard &amp; DB Governance</td></tr>
  <tr><td>Doctor (Sample)</td><td>dr.meera@medicare.ai (DOC-1001..1010)</td><td class="center">Doctor@123</td><td>10 Specialists seeded across 10 fields</td></tr>
  <tr><td>Patient (Sample)</td><td>ananya@medicare.ai (PAT-1001..1010)</td><td class="center">Patient@123</td><td>10 Patients seeded; 3 meds &amp; visits for Ananya</td></tr>
</table>

</body>
</html>
"""

with open("report_assets/report_print.html", "w", encoding="utf-8") as f:
    f.write(HTML_TEMPLATE)

abs_html = os.path.abspath("report_assets/report_print.html")
abs_pdf = os.path.abspath("MediCare_AI_Project_Report.pdf")

subprocess.run([
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "--headless=new",
    "--disable-gpu",
    "--no-pdf-header-footer",
    f"--print-to-pdf={abs_pdf}",
    f"file://{abs_html}",
], check=True)
print(f"Generated PDF at {abs_pdf}")
