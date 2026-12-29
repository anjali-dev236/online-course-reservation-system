# Exercise 4: Study and Usage of a Design-Phase CASE Tool: Draw.io (diagrams.net)

**Project:** Online Course Reservation System (EduReserve)

**Aim:** To study the concept and classification of CASE tools and to learn the features and usage of **Draw.io (diagrams.net)** as a design-phase CASE tool for creating UML diagrams, ER diagrams, DFDs, flowcharts and system architecture diagrams.

---

## 1. Introduction to CASE Tools

Software engineering produces many models before code is written: requirement models, data-flow models, object models, database models and architecture models. Drawing and maintaining these models by hand is slow, inconsistent and hard to change. **Computer-Aided Software Engineering (CASE)** tools provide automated support for these activities, so engineers can create, check, store, share and revise models quickly and consistently.

## 2. Meaning of CASE Tools

**CASE** stands for **Computer-Aided Software Engineering**. A CASE tool is a software application that supports one or more software-development activities (planning, analysis, design, coding, testing, documentation, configuration management or maintenance) by automating them or by giving them a structured, graphical environment.

> *A CASE tool is a software package that helps software engineers analyse, design, implement, test and maintain software by automating tasks and enforcing standard notations and methods.*

**Components of a CASE environment:**

| Component | Description |
|---|---|
| Central repository / data dictionary | Stores the models, their elements and relationships |
| Diagramming tools | Create DFDs, UML, ER and other diagrams using standard notation |
| Report generators | Produce documentation from the models |
| Analysis and consistency checkers | Detect errors and inconsistencies in the models |
| Code generators / reverse engineering | Convert models to code or code back to models |
| Configuration / project management | Track versions, changes, schedules and resources |

## 3. Classification of CASE Tools

### 3.1 By life-cycle phase supported

| Class | Phases | Purpose | Examples |
|---|---|---|---|
| **Upper CASE** (front-end) | Planning, requirements analysis, design | Models, diagrams, specifications | Draw.io, StarUML, Visual Paradigm, Lucidchart, Enterprise Architect |
| **Lower CASE** (back-end) | Implementation, testing, maintenance | Code generation, debugging, testing, version control | VS Code, PyCharm, Pytest, Selenium/Playwright, Git |
| **Integrated CASE (I-CASE)** | Whole life-cycle | Upper + lower CASE with a shared repository | IBM Rational suite, Visual Paradigm Enterprise |

### 3.2 By function

| Category | Examples | Use in EduReserve |
|---|---|---|
| Diagramming / modelling tools | Draw.io, StarUML | All UML, DFD and ER diagrams (Exercise 5) |
| Database design tools | MySQL Workbench, dbdiagram.io | Physical schema checks, SQL execution |
| Documentation tools | Markdown, MS Word | Practical file |
| Project management tools | MS Project, GanttProject, Jira | Phase planning, risk tracking |
| Configuration management tools | Git, GitHub | Version control (Exercise 3A) |
| Testing tools | Pytest, coverage.py, Playwright | Unit, integration and E2E tests (Exercises 6–8) |
| Programming / IDE tools | VS Code | Implementation |
| Prototyping / UI tools | Figma, Draw.io wireframes | Screen layouts |

### 3.3 By scope of integration

- **Tools:** support a single task (e.g. a diagram editor).
- **Workbenches:** integrate several tools for one phase (e.g. an analysis-and-design workbench).
- **Environments:** support the whole process with a shared repository (I-CASE).

## 4. Introduction to Draw.io (diagrams.net)

**Draw.io**, now branded **diagrams.net**, is a free, open-source, browser-based and desktop diagramming application developed by JGraph Ltd. It is built on the *mxGraph* JavaScript library. Diagrams are saved as XML (`.drawio` files) that can be stored locally, in Git or in cloud storage (Google Drive, OneDrive, GitHub, GitLab, Dropbox).

| Attribute | Detail |
|---|---|
| Developer | JGraph Ltd. |
| Licence | Apache 2.0 (open source); free to use |
| Platforms | Web (app.diagrams.net), Windows, macOS, Linux desktop apps, VS Code extension, Confluence/Jira plug-ins |
| File format | `.drawio` / `.xml` (mxGraph XML, optionally compressed); export to PNG, JPEG, SVG, PDF, HTML, VSDX |
| Category | Upper-CASE diagramming / modelling tool |

## 5. Features of Draw.io

1. **Large shape libraries:** UML (class, use case, sequence, activity, state, component, deployment), Entity Relation, Flowchart, BPMN, network, AWS/Azure/GCP architecture, mock-ups and more.
2. **Drag-and-drop editing** with snapping, grid, guides, alignment, distribution and automatic layouts (tree, organic, horizontal flow).
3. **Smart connectors** that stay attached when shapes move; straight, orthogonal, curved and entity-relation edge styles; UML arrowheads (inheritance, composition, aggregation, dependency).
4. **Text and HTML labels**, rich formatting and per-shape styles (fill, stroke, font, shadow, opacity).
5. **Layers, multiple pages** (tabs) per file, grouping, containers and swimlanes.
6. **Import / export:** PNG, SVG, PDF, VSDX, HTML, XML; import from Visio, Gliffy and Lucidchart; **Arrange → Insert → Advanced → SQL / CSV / PlantUML / Mermaid** to generate diagrams from text.
7. **Storage integration** with Google Drive, OneDrive, GitHub and local device. Works **offline** in the desktop app.
8. **Collaboration:** real-time co-editing (cloud storage), comments, revision history.
9. **Privacy:** diagrams are processed in the browser; no account is required.
10. **Editable XML source** that can be generated or version-controlled (used in this project, see §9.6).

## 6. Advantages

| Advantage | Explanation |
|---|---|
| Free and open source | No licence cost, which suits academic projects (economic feasibility) |
| No installation needed | Runs in any browser; desktop app available for offline exam halls |
| Standard notation | Built-in UML 2.x, Chen/Crow's-foot ER, Yourdon/Gane-Sarson DFD shapes |
| Easy to learn | Familiar drag-and-drop interface |
| High-quality export | Vector SVG/PDF for documentation without loss of quality |
| Version-control friendly | Text-based XML can be committed to Git and compared |
| Cross-platform | Windows, Linux, macOS, web |
| Integration | VS Code extension lets diagrams live next to source code |

## 7. Limitations

| Limitation | Effect |
|---|---|
| Pure diagramming tool, no semantic model | It does not check UML rules (for example, it allows an arrow between two use cases without a stereotype) |
| No code generation or round-trip engineering | Classes must be implemented manually; changes in code are not reflected automatically |
| No simulation or validation | Sequence or activity diagrams cannot be executed |
| Manual consistency | The same entity drawn in several diagrams must be kept consistent by the designer |
| Large diagrams | Performance and readability drop with hundreds of shapes |
| Real-time collaboration | Requires cloud storage; offline desktop files are single-user |

## 8. Applications in Software Engineering

- **Requirements analysis:** context diagrams, DFDs, use case diagrams.
- **System design:** architecture, component and deployment diagrams.
- **Object-oriented design:** class, sequence, activity and state machine diagrams.
- **Database design:** ER diagrams and physical schema diagrams.
- **Process modelling:** flowcharts, BPMN, swimlane diagrams.
- **Project management:** Gantt-like timelines, Git branching diagrams, organisational charts.
- **UI design:** wireframes and mock-ups.
- **Testing:** control-flow graphs for white-box testing, state-transition diagrams for black-box testing.
- **Documentation:** embedding exported diagrams into SRS/SDD documents.

## 9. How Draw.io Supports the Design Phase

The design phase turns the SRS into a blueprint. Draw.io supports this as follows:

1. **Visual modelling:** abstract requirements become concrete diagrams that stakeholders can review.
2. **Multiple views:** the functional view (use case, DFD), structural view (class, ER, schema), behavioural view (sequence, activity, state) and architectural view, all kept as pages of a single tool.
3. **Communication:** exported figures go straight into the SRS and SDD.
4. **Iteration:** changing a diagram is quick, which encourages refinement during design reviews.
5. **Traceability:** diagram element names match the requirement IDs, table names and class names used in the code.
6. **Version control:** `.drawio` files are configuration items (CI-DGM-01..15) managed in Git.

### 9.1 How Draw.io is used for UML diagrams

*Shape library → **UML** (and **UML 2.5**).*

- **Use case diagram:** *Actor* shapes for Student/Administrator/Visitor, *Ellipse* (use case) shapes, a *Container* rectangle as the system boundary, dashed open-arrow connectors labelled `«include»` / `«extend»`, and a hollow-triangle connector for actor generalisation.
- **Class diagram:** the *Class* shape (three compartments: name, attributes, operations), *Interface* and *Enumeration*. Connectors use *Association*, *Aggregation* (hollow diamond), *Composition* (filled diamond), *Generalisation* (hollow triangle) and *Dependency* (dashed arrow), with multiplicities (`1`, `0..*`) as edge labels.
- **Sequence diagram:** the *Lifeline* shape (participant box + dashed line), *Activation* bars, solid arrows for synchronous messages, dashed arrows for returns, and the *Frame* shape labelled `alt` / `loop` for combined fragments.
- **Activity diagram:** *Initial* (filled circle), *Action* (rounded rectangle), *Decision/Merge* (diamond), *Fork/Join* (bar) and *Final* (bullseye) nodes, with guards `[yes]` / `[no]` on edges.
- **State machine diagram:** *State* shapes (rounded rectangle), initial and final pseudo-states, transitions labelled `event [guard] / action`.

### 9.2 How Draw.io is used for ER diagrams

*Shape library → **Entity Relation**.*

- **Chen notation:** *Entity* (rectangle), *Weak entity* (double rectangle), *Relationship* (diamond), *Attribute* (ellipse; key attributes underlined using *Format → Text → Underline*), with cardinalities `1`, `N`, `M` as edge labels.
- **Crow's-foot / physical design:** the *Table* shape (header + rows), *ER* edge styles with *ERmandOne*, *ERmany* and *ERzeroToMany* arrowheads.
- **Generate from SQL:** *Arrange → Insert → Advanced → SQL* pastes `CREATE TABLE` statements (e.g. from `database/schema.sql`) and generates table shapes automatically.

### 9.3 How Draw.io is used for DFDs

*Shape libraries → **General / Flowchart**, or search "data flow".*

- **Yourdon–DeMarco notation:** *Process* = circle, *External entity* = rectangle, *Data store* = open-ended rectangle (two parallel lines), *Data flow* = labelled arrow.
- **Gane–Sarson notation:** rounded rectangle for process, open-ended rectangle with an ID compartment for the store (used in this project: `D1 | Students`).
- Levelling: one **page per level** (Level 0 context, Level 1, Level 2) in the same file, with consistent process numbering (0.0 → 1.0…7.0 → 3.1…3.6).

### 9.4 How Draw.io is used for flowcharts

*Shape library → **Flowchart**:* Terminator (start/end), Process (rectangle), Decision (diamond), Input/Output (parallelogram), Predefined process, Document and Connector. *Arrange → Layout → Vertical Flow* arranges them automatically. A **control flow graph** (CFG) for white-box testing is drawn the same way using circles for nodes (Figure 13).

### 9.5 How Draw.io is used for system architecture diagrams

*Shape libraries → **General, Networking, Cloud (AWS / Azure / GCP)**:* containers (rounded rectangles) for tiers, a *Cylinder* for the database, *Note* shapes for configuration, and connectors labelled with protocols (HTTP, JSON, TCP 3306). Group related components with *Arrange → Group* and use *Layers* to show or hide details.

### 9.6 Draw.io in this project

All 15 project diagrams are stored as editable files in `diagrams/drawio/`. To keep diagrams **consistent with the code**, they are described once in a small Python script (`diagrams/src/`). The script writes standard Draw.io XML and also exports SVG/PNG for the documents, the same way Draw.io's own *Arrange → Insert → Advanced* feature builds diagrams from text. Every file was opened and checked in the real Draw.io editor (screenshots below), where it can be edited freely.

![Use case diagram open in Draw.io](../screenshots/drawio/drawio_editor_05_use_case_diagram.png)

*Figure 4.1: `05_use_case_diagram.drawio` opened in the Draw.io editor (app.diagrams.net). Note the UML shape library on the left and the page tab name at the bottom.*

![ER diagram open in Draw.io](../screenshots/drawio/drawio_editor_09_er_diagram.png)

*Figure 4.2: `09_er_diagram.drawio` opened in Draw.io. Every entity, attribute and relationship is an editable shape.*

## 10. Steps to Create Diagrams in Draw.io

**General procedure**

1. Open **https://app.diagrams.net** (or the desktop app) → choose where to save (*Device*, Google Drive, GitHub…).
2. *Create New Diagram* → choose a **blank diagram** or a template (e.g. *UML*, *Entity Relation*) → name it, for example `05_use_case_diagram.drawio` → **Create**.
3. In the left panel click **+ More Shapes** and enable the libraries you need: *UML*, *Entity Relation*, *Flowchart*, *Networking*.
4. **Drag shapes** onto the canvas. Double-click a shape to type its label.
5. **Connect shapes:** hover over a shape, drag from a blue connection arrow to the target shape. Select the connector and set the arrow style in *Format → Style* (line, arrowheads, dashed).
6. **Label connectors:** double-click a connector to add text (e.g. `«include»`, `1`, `N`, `reservation request`).
7. **Format:** use the right-hand *Format* panel for fill colour, line colour, font, underline (key attributes), and alignment. Use *Arrange → Align / Distribute* for neat spacing.
8. **Organise:** add one **page** per diagram level (right-click the page tab → *Insert page*) and use *Layers* for optional detail.
9. **Save** (Ctrl + S) as `.drawio` and commit it to Git.
10. **Export** for documents: *File → Export as → PNG / SVG / PDF*. Choose *Border width 10*, *Transparent background* off, and *Include a copy of my diagram* if the PNG should remain editable.

**Example: creating the use case diagram for EduReserve**

1. Insert a large rounded rectangle titled *Online Course Reservation System* (system boundary).
2. Drag three *Actor* shapes outside the boundary: *Visitor*, *Student* (left) and *Administrator* (right).
3. Drag *Use case* ellipses inside the boundary: Register Account, Browse Courses, Reserve Course, Cancel Reservation, Manage Courses, and so on.
4. Connect actors to use cases with plain *Association* lines.
5. Connect *Reserve Course* → *Check Seat Availability* with a dashed open arrow labelled `«include»`, and *Search & Filter* → *Browse Courses* with `«extend»`.
6. Connect *Student* → *Visitor* with a *Generalisation* arrow (hollow triangle).
7. Align, save and export as SVG.

## 11. Importance of UML and System Design

- **Common language:** UML is an ISO-standard (ISO/IEC 19501) notation understood by analysts, developers, testers and clients.
- **Abstraction:** diagrams hide implementation detail and expose structure and behaviour, which helps the team reason about complex rules such as seat locking.
- **Early defect detection:** design reviews of diagrams find missing requirements (e.g. "what happens to the seat when an admin rejects a confirmed booking?") before coding, when fixes are cheap.
- **Blueprint for implementation:** the class diagram maps directly onto `models.py`, the ER diagram onto `schema.sql`, the sequence diagram onto `reserve_course()`, and the state machine onto the status checks.
- **Basis for testing:** use cases → system test scenarios; state diagrams → state-transition tests; CFGs → path coverage (Exercise 7).
- **Documentation and maintenance:** new developers understand the system quickly from its diagrams.

## 12. Conclusion

CASE tools improve the productivity, quality and consistency of software engineering work. Draw.io is a free, cross-platform upper-CASE diagramming tool with rich standard shape libraries, an open XML format and excellent export options, which makes it well suited to the design phase of an academic project. Its main limitation is the lack of semantic checking and code generation, so designers must keep diagrams consistent with each other and with the code. This project does that by generating the diagrams from a single description and checking them against the implementation. Exercise 5 applies Draw.io to produce the complete design of the Online Course Reservation System.
