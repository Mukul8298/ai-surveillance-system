# AI-Based Smart Surveillance System Using Python, OpenCV, YOLO, Flask, React and SQLite
Student name  [Enter here]
Roll number  [Enter here]
College  [Enter here]
University  [Enter here]
Department  [Enter here]
Supervisor  [Enter here]
Academic session  [Enter here]
Submission date  [Enter here]

## Certificate template

### For completion by the institution

This page is a draft for review. It carries no approval until the responsible institution verifies the work and supplies the relevant signatures.

College  [Enter here]
University  [Enter here]
Department  [Enter here]
The project named on the cover has been submitted by the following student for consideration toward the stated academic requirement.

Student  [Enter here]
Roll number  [Enter here]
Programme  [Enter here]
Academic session  [Enter here]
Supervisor  [Enter here]
Place and date  [Enter here]
### Institutional review

Supervisor signature  [Enter here]
Department signature  [Enter here]
Seal or record number  [Enter here]

## Declaration template

### Student review required

Read and adapt this declaration to your institution’s policy. Sign only after checking the project, running it yourself and disclosing all assistance.

I submit the project identified on the cover for academic review. My own contribution, the work of collaborators, software assistance and external material are described below. I understand that a pretrained model and the demonstration footage were obtained from other sources. I will distinguish their contribution from the code, evaluation and analysis that I performed.

Student  [Enter here]
Roll number  [Enter here]
Programme  [Enter here]
My contribution  [Enter here]
Collaborators  [Enter here]
AI assistance  [Enter here]
Other resources  [Enter here]
I have reviewed the evidence accompanying the report and identified any checks I did not perform personally.

Place and date  [Enter here]
Student signature  [Enter here]

## Acknowledgement

### Draft for adaptation

This project draws on the work of the open-source communities behind Python, OpenCV, Ultralytics, PyTorch, Flask, SQLite, React and the supporting browser tools. Their libraries make it possible to study image processing, inference and full-stack design within one locally runnable application.

Coverr supplied the city footage used for the demonstration through Wikimedia Commons. The source and licence are listed in the references. The supplied sample allowed the video pipeline to be exercised without opening a physical camera.

The code and supporting materials were prepared with AI assistance. Before submission, record the work you personally completed, describe any additional guidance and follow your institution’s disclosure requirements.

### Optional personal acknowledgements

Supervisor  [Enter here]
Laboratory or course  [Enter here]
Additional support  [Enter here]
Specific contribution  [Enter here]

## Abstract

A short video can contain many similar frames. Logging every visible object on every frame creates repetitive records, while storing footage creates a separate privacy burden. This project investigates how a local application can show immediate visual estimates and keep a smaller history for review.

Watchline accepts an authorized video or a local webcam selected by an administrator. OpenCV reads and samples frames. A pretrained YOLOv8n detector produces labelled boxes for five categories. A grayscale difference routine detects changing regions independently of category recognition. The software counts visible person boxes, then reduces repeated observations to one event per class during a configurable interval.

Flask exposes controls, a JPEG stream and JSON summaries. SQLite stores settings, sources, review items and event metadata. A React interface presents live estimates and historical charts. An operator can switch off new records without losing the live preview.

The evaluation used a public-domain video and temporary databases. Twelve backend tests, three frontend unit tests and a Chrome walkthrough passed. This evidence supports functional integration on the tested computer. It does not establish deployment accuracy, physical camera compatibility or a minimum processing speed.

### Keywords

Computer vision, sampled inference, motion detection, local processing, event history, human review.


## Table of contents

2. Certificate template
3. Declaration template
4. Acknowledgement
5. Abstract
6. Table of contents
7. Introduction
8. Problem statement
9. Objectives and project scope
10. Existing and proposed systems
11. Literature review
12. Feasibility study
13. Hardware and software
14. Requirements and acceptance
15. System architecture
16. Use case diagram
17. Activity diagram
18. Sequence diagram
19. Deployment diagram
20. Data flow • context
21. Data flow • level 1
22. Entity relationship diagram
23. Database design and CRUD
24. AI methodology
25. Object detection and counting
26. Motion detection
27. Event policy and pseudocode
28. Backend implementation
29. Frontend and navigation
30. API integration
31. Sign-in screen
32. Dashboard evidence
33. Live monitoring evidence
34. Alert review evidence
35. Event history evidence
36. Analytics evidence
37. Camera management evidence
38. Settings evidence
39. Testing methodology
40. Test cases and actual results
41. Results and discussion
42. Limitations and privacy
43. Future scope and conclusion
44. References
45. Appendix • demonstration log

## Introduction

### The design question

Imagine a lecturer demonstrating computer vision on a laptop. A person moves through the picture, pauses, and leaves. The lecturer wants to show what the model currently sees, when the image changed, and which observations were stored. These three questions have different answers and require different data.

A single current frame supplies a person estimate. A comparison with an earlier frame supplies a motion indication. A database query supplies historical totals. Watchline makes these distinctions visible and lets a student follow the same observation from a pixel array to a table row.

### Educational contribution

The project integrates an existing detector with conventional image processing and web development. Its contribution is the design of this application, its event policy, review workflow and repeatable functional tests. No new neural architecture or training procedure is claimed.

### Reading the report

The first chapters establish scope and requirements. The diagrams then describe system boundaries and execution order. Implementation chapters explain the calculations. The final chapters connect the observed software behaviour to its limitations and propose a separate evaluation of model quality.


## Problem statement

### A mismatch of time scales

A video player presents frames continuously. A human reviewer wants a manageable list of observations. A database needs a clear meaning for each row. If the application inserts an event for every processed frame, a stationary object can dominate the history simply because it remains visible.

Consider a hypothetical input delivering 30 frames each second. Processing one in three gives ten candidate frames per second under ideal conditions. A continuously visible person could generate 600 rows in one minute under a per-frame rule. A ten-second class cooldown instead permits six person events in the half-open interval from zero to sixty seconds. These are arithmetic examples, not timing measurements.

### A second ambiguity

Two people visible at the same time might generate one grouped event. One person remaining in the scene can generate multiple events. The design must keep a current count separate from a total of database rows and avoid suggesting identity or attendance.

### Research question

Can a single local application connect sampled detection to reviewable metadata while keeping control over source activation, retention and review? The acceptance tests evaluate this integration. They do not attempt to infer anyone’s intentions.


## Objectives and project scope

### Functional goals

1. Accept a local webcam or an explicitly authorized sample file. Do not open a device during registration or on page load.

2. Display sampled frames with category, score and bounding rectangle. Count currently visible person detections and show motion independently.

3. Save a limited record of repeated observations. Link an optional review item and preserve camera context after source removal.

4. Let an administrator filter and export records, review alerts and inspect hourly, daily and weekly aggregates.

5. Provide repeatable tests, an example source and explanations suitable for a practical demonstration.

### Boundary

One operator uses one laptop and one worker at a time. Multiple configured inputs are supported, with switching after Stop. The application does not discover cameras on a network. Only local video files and numeric local devices are accepted.

There is no face matching, biometric database, cross-camera association or unique visitor count. A prediction is an estimate of an object category. The application assigns no threat label or intent. These boundaries also constrain how results may be described in a viva.


## Existing and proposed systems

### Baseline workflows

A basic video player lets an observer watch or seek footage. Its timeline identifies positions in a file, but the observer must interpret the content. A simple difference detector can point to changed regions without saying whether a person, a moving object or a shadow caused the change.

A frame-by-frame object detection script adds category estimates. Alone it typically leaves decisions about persistence, authorization, error reporting and review to the developer. These are conceptual baselines selected for comparison. This project did not benchmark commercial systems.

### Proposed workflow

The local administrator selects a source, reviews the image with model annotations and inspects a separate history. A configurable interval suppresses repeated labels. An optional pending alert is a task for the reviewer. A confirmed review updates the status without changing the detection count.

### Design trade-off

Discarding images reduces the amount of retained information. It also means a reviewer cannot replay an event from the database. The demonstration can be repeated from the original authorized file, but timestamps represent processing time. They are not frame offsets for reconstructing a previous session.


## Literature review

### Single-stage detection

Redmon and colleagues described a detector that jointly estimates locations and classes from a full image [1]. This provides a useful starting point for explaining why an inference call can return several candidate objects. Their original architecture is distinct from the later YOLOv8 model used here. Results from that paper cannot be assigned to this application.

### Pretrained models

Ultralytics documents the YOLOv8 family and the small YOLOv8n detection weights [2]. The project uses that release for CPU inference and restricts the output categories. A pretrained model avoids collecting local training images. It still carries the assumptions and limitations of its training distribution.

### Classical image processing

OpenCV describes finding contours from binary images [3]. In this implementation the binary mask comes from thresholded frame differences. Contours measure changed patches. No semantic object label follows directly from their area.

### Integrity and web state

SQLite documents foreign key enforcement and delete actions [4]. These mechanisms implement the different lifetimes of sources, events and alerts. Flask’s security guidance covers cookie attributes and host checks [5]. The application uses those concepts within a tightly limited loopback demonstration.

### Synthesis

The application brings these established techniques into a single inspectable pipeline. Its evaluation focuses on their connections, with a separate future protocol for measuring accuracy.


## Feasibility study

### Technical feasibility

The demanding operation is neural inference. One worker, CPU execution, a configurable input size and frame sampling bound the work the application requests. Keeping one most recent JPEG limits growth when the viewer consumes images slowly. This design cannot guarantee a specific throughput on an arbitrary processor.

### Economic feasibility

No paid recognition service or remote database is required. The student still needs a compatible laptop, installation bandwidth and local storage. Package and weight licences should be reviewed for any use beyond the intended academic demonstration. The supplied sample is identified separately in [6].

### Operational feasibility

A single CLI account and seeded demo source reduce setup. One active input is enough to teach the pipeline, and a browser replaces a separate desktop client. Operating system camera permissions, codec variation and a first model load remain sources of friction.

### Schedule and evaluation

The implementation sequence moves from schema to vision, routes, UI and integration tests. A short, repeatable clip makes it feasible to repeat checks without recruiting people. Validating a camera fleet, running a longitudinal study and obtaining labelled data would require a separate project.


## Hardware and software

### Target configuration

The design target is a 64-bit Core i5-class laptop, 8 GB RAM and integrated graphics. The model runs on the CPU. A webcam is optional. Keep several gigabytes free for packages, caches and local data. No minimum frame rate or memory ceiling has been established on the target specification.

### Tested runtime

The functional run used an Intel Mac, Python 3.11.18, Node 20.19.6 and npm 11.12.1. The Python requirements pin Flask 3.1.2, Flask-CORS 6.0.2, python-dotenv 1.2.1, Pytest 8.4.2, OpenCV 4.10.0.84, NumPy 1.26.4, Ultralytics 8.3.228, Torch 2.2.2 and Torchvision 0.17.2.

### Frontend stack

React 18.3.1 renders views. React Router 6.30.3 maps addresses to pages. Tailwind 3.4.17 and custom CSS style a responsive layout. Lucide React supplies icons. Recharts 2.15.4 renders data series. Vite 6.4.3 builds and serves the frontend. Native fetch carries browser requests.

### Portability

The installation guide includes Windows and macOS commands. Only the recorded environment was executed. Binary wheels and device permissions differ across platforms, so each additional platform needs a repeat of the acceptance tests.


## Requirements and acceptance

### Functional requirements

FR1. A local account must be initialized without preset credentials. Anonymous access to event history must fail. Test using a fresh client, an incorrect password and a valid account.

FR2. The administrator can manage local sources. Registration must reject unlisted filenames and duplicate inputs. A start request for a webcam without explicit consent must fail.

FR3. The demo must yield a processed image and expose a person estimate. Stop and file end must release the source. Check an MJPEG part, worker state and database status.

FR4. Repeated classes must obey the recording interval. A review must preserve the underlying event. Filters, export and analytics must agree on the meaning of a row.

### Non-functional requirements

NFR1. No automatic recording of video. The reviewer can disable metadata storage and shorten retention. Verify that saved rows remain absent when storage is off.

NFR2. Keep capture separate from request handling. The browser must be able to navigate while detection continues. Verify this in the walkthrough.

NFR3. Restrict the development services to loopback and keep generated secrets out of distribution. The interfaces must show idle, busy, ready and error states. Physical permission and disconnection checks remain manual.


## System architecture

![Figure](diagrams/architecture.png)

### Five responsibilities

React renders the interface. Flask validates actions and serializes responses. OpenCV and YOLO convert frames into estimates. The event service determines whether a record is due. SQLite stores the resulting metadata.

### Two outputs

The live branch keeps the newest annotated JPEG in RAM. The historical branch stores a much smaller description. Turning off metadata recording affects the historical branch while the preview continues. The web server provides both outputs to an authenticated viewer.


## Use case diagram

![Figure](diagrams/use_case.png)

### Actor and preconditions

The local administrator is the only application actor. Before a monitored session the operator needs a configured source, a valid login and permission to use the material. Selecting a webcam requires a fresh confirmation at each start.

### Completion conditions

A review changes an alert to reviewed. Export produces a CSV from the selected filters. Deletion removes an event and its dependent alert. Signing out requests worker shutdown and clears the current browser session.


## Activity diagram

![Figure](diagrams/activity.png)

### Decision points

The interface requests confirmation for webcam use and the server checks the consent flag. If the input is a previously authorized file, the worker checks that it still exists in the local folder. Failed checks must not quietly switch to another source.

### Cleanup

The worker uses a finally block to release an opened capture, clear the JPEG, reset visible people and mark the source inactive. The final message distinguishes ordinary stop, video end and common errors.


## Sequence diagram

![Figure](diagrams/sequence.png)

### An asynchronous start

A 202 response confirms that the start request has been accepted. Model loading and opening the device can still fail. Status polling exposes these failures and maintains the viewer heartbeat. The stream waits for the worker to publish its latest JPEG.

### Commit boundary

The event insert and optional alert insert share one transaction. Dashboard statistics are read in separate requests. A browser can briefly display two successive snapshots because these requests complete at different times.


## Deployment diagram

![Figure](diagrams/deployment.png)

### Local deployment

One browser requests the Vite site. Vite forwards /api requests to Flask on loopback. The Flask process owns the worker and opens short SQLite connections. It does not need a remote inference service.

### Single process assumption

Running independent Flask workers would create separate in-memory camera states and signing keys. The launcher therefore uses one local process without a reload worker. The development configuration is unsuitable for exposure to a public network.


## Data flow • context

![Figure](diagrams/dfd0.png)

### Inputs

The administrator submits credentials, source selections, filters and settings. A local source supplies decoded images through OpenCV only while a capture session is active.

### Outputs

The same operator receives a preview, status values, estimates, charts, alerts and optional CSV downloads. There is no outbound notification service. The downloaded CSV is outside the application’s retention mechanism and requires separate handling.


## Data flow • level 1

![Figure](diagrams/dfd1.png)

### Logical stores

Configuration groups account, source and setting rows. History groups detections and review items. These are logical divisions of the same SQLite file. API reads supply dashboard figures and list results. Mutating routes also update configuration and review state.

### Transient data

Frames pass through the vision process and the streaming response. The previous grayscale frame is held only to compare successive samples. A single current JPEG replaces the older preview as frames arrive.


## Entity relationship diagram

![Figure](diagrams/er.png)

### Relationships

A camera can contribute many events. An event can have at most one alert because alerts.event_id is unique. Camera deletion sets the reference on existing events to null. The camera_name snapshot preserves their original source label.

### Separate configuration

Settings hold shared preferences with unique keys. The user table stores the administrator account. There is no subject table, identity identifier or biometric column. Database documentation includes the individual definitions and queries.


## Database design and CRUD

### Transaction design

database.connect enables foreign keys on each connection. It yields a named-row interface and closes after a commit or rollback. WAL supports concurrent reads during short writes. SQLite still serializes writers. The design avoids holding transactions across expensive inference calls.

### Example lifecycle

A camera registration inserts a row with a unique label and source pair. Reading the camera list supplies the dropdown. A PUT request changes the label only when the camera is idle. DELETE removes the configuration while preserving old records through the nullable reference.

```
INSERT INTO cameras(name,source_type,source) VALUES (?,?,?)
```

```
SELECT id,name,status FROM cameras ORDER BY id
```

```
UPDATE cameras SET name=? WHERE id=?
```

```
DELETE FROM cameras WHERE id=?
```

### Indexes and retention

Time and compound indexes support common date, camera and type filters. A status index supports the pending queue. The server binds values separately from query structure. Searching arbitrary substrings can still scan many rows.

Pruning uses UTC timestamps and a rolling number of days. It runs on initialization, a periodic request check, settings changes and eligible writes. A powered-off laptop cannot purge records until the application runs again. CSV copies are separate from the database.


## AI methodology

![Figure](diagrams/ai_flow.png)

### Order matters

Motion compares the unannotated image with its previous reference. Otherwise moving labels could introduce artificial changes. The detector annotates a copy resized to a maximum side of 960 pixels. Its network image size is a separate preference.

### Data passed forward

The detector returns class-score pairs, the counter returns an integer and motion returns a boolean. These compact values are enough to decide whether to insert an event. Box coordinates are used for display and are not persisted.


## Object detection and counting

### Bounding boxes

Each selected frame is supplied to YOLOv8n [2]. The application requests predictions for person, backpack, bottle, chair and laptop. A returned box has two corner coordinates, a predicted class and a confidence score. OpenCV draws the rectangle and a compact text label on the frame.

### Confidence

The default threshold is 0.40. A lower threshold may admit more weak predictions. Raising it can remove genuine objects as well as false alarms. The score is model output for a particular prediction. It is not a measured accuracy rate for the application.

### Counting rule

Let B(t) be the accepted detections for a sampled frame t. Count one for each member labelled person. No linking between consecutive frames occurs. Consequently a missed or duplicate box directly affects the visible estimate.

```
people(t) = sum(1 for box in B(t) if box.label == "person")
```

### Worked example

Suppose two people have scores 0.91 and 0.72. Both exceed 0.40. The current count is two. If the class is eligible, the event captures a count of two and the strongest score of 0.91. A later event can refer to the same scene. Neither row establishes who was there.


## Motion detection

### Frame preparation

OpenCV resizes each sampled frame to 320 by 180, converts it to grayscale and applies an 11 by 11 Gaussian blur. This gives the area threshold a fixed coordinate system even when the network resolution changes. The fixed aspect ratio can distort non-widescreen sources.

### Difference and threshold

For two successive smoothed images, compute the absolute difference at each pixel. Values above 22 become foreground. All other pixels become background. Two dilation iterations expand nearby foreground regions. External contours trace their outer boundaries [3].

```
difference(x,y) = abs(current(x,y) - previous(x,y))
```

```
motion = any(contour_area >= minimum_area)
```

### Sensitivity

The default minimum is 600 square pixels. Smaller areas make small moving regions more likely to qualify. The first frame initializes the reference and cannot establish change by itself. Motion has no class confidence, so its database score is null.

### Failure modes

A bright light switching on can change nearly every pixel. A weakly lit object may create too little contrast. Frame sampling also changes how far a region moves between comparisons. A motion event describes image change without assigning a cause.


## Event policy and pseudocode

### Session-level suppression

A recorder belongs to one source session. For each class it keeps the monotonic time of the most recent recorded event. The monotonic clock measures intervals without depending on calendar adjustments. SQLite supplies UTC timestamps for history.

```
if storage disabled: return
```

```
best = strongest score for each accepted class
```

```
if motion detected: add motion with no score
```

```
for label in best:
```

```
    if never saved or elapsed >= interval:
```

```
        insert event with current people and best score
```

```
        if notifications enabled: insert linked alert
```

```
        remember this time for the label
```

### Worked trace

At second zero, two person boxes and a chair yield one person row and one object row. A motion flag adds a third. Repeating at seconds one and nine yields no additional rows with a ten-second interval. Repeating at ten yields three more rows. The controlled test checks precisely this six-row outcome.

### Interpretation

The rule reduces repeated writes. It can suppress a newly arrived person within the same interval because it groups by class, not individual. Reopening the source creates a new recorder. Changing sample rate, threshold or cooldown changes chart totals and should be recorded when comparing sessions.


## Backend implementation

### Startup

The factory creates Flask, a per-process signing key and a single Monitor. A schema initialization step creates tables and inserts default preferences. The first configured video is seeded once. A separate CLI command asks for the administrator email and password. Only a password hash is stored.

### Request boundary

The local server checks the origin, JSON content type for mutations and signed login state. The user interface and the stream share a same-origin proxy. Flask blueprints divide authentication, source management, monitoring, events, analytics and settings. Errors carry a status and a short message.

### Concurrency

The worker owns the capture handle and model. A lock protects conflicting changes such as editing an active source. Stop sets an event and waits outside the lock. The worker checks its stop flag and releases the device on the cleanup path. A device driver that blocks can delay this step.

### Viewer lifetime

The browser periodically asks for status. If no heartbeat arrives for over 30 seconds, the loop stops on a subsequent check. This helps when a tab closes. It is not an immediate hardware cutoff. A second logged-in tab can continue the heartbeat. Use Stop explicitly before leaving the workstation.


## Frontend and navigation

![Figure](diagrams/navigation.png)

### Shared state

App requests the active account, then Workspace loads status, totals, cameras and settings. React Router switches views within the workspace. The periodic hook schedules another request after the last completes and ignores late replies after navigation.

### Reusable parts

The history table also powers the alert page. Preferences supplies common confidence and resolution controls to two pages. Recharts components request five series. Idle, loading and failed states are shown without inventing sample statistics.


## API integration

### Follow a start request

The operator chooses a camera. React sends a JSON object to the Vite proxy. Flask checks that the account is signed in, the camera exists and no worker is busy. Webcam requests also need explicit consent. The response carries an initial worker state.

```
POST /api/monitoring/start
```

```
{"camera_id":1}
```

```
GET /api/monitoring/status
```

A successful start returns 202. A busy worker returns 409. A missing source ID returns 404 when it is valid but unknown. Permission denial returns 403. Subsequent status polling communicates the outcome of opening the actual input.

### Follow a historical query

```
GET /api/events?type=person&page=1&size=10
```

The server validates filters, runs a count and reads the requested page. The UI uses the total for navigation. An export link sends the same filters without limiting rows to that page. Review PATCH and event DELETE act on different IDs.

### Calendar conventions

Storage uses UTC timestamps. The browser renders local time. The API groups events by local day, hour and Monday-start week. Empty periods receive zeroes. Category and type distributions use all retained history. The object chart excludes motion. See the API reference for the full contract.


## Sign-in screen

![Figure](screenshots/login.png)

### Captured application view

The email and password form includes a visibility toggle and browser validation. The password is initially hidden. The browser test used a disposable account and verified logout. The distributed database contains no account.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Dashboard evidence

![Figure](screenshots/dashboard.png)

### Captured application view

The captured dashboard shows five visible people and two retained events at one sampled moment. The preview and metrics update separately. One event represents person detections and another represents motion. These two rows do not describe the number of distinct people.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Live monitoring evidence

![Figure](screenshots/monitor.png)

### Captured application view

The demonstration uses the CC0 street clip [6]. The worker draws accepted boxes and scores. Start and Stop control one active source. The processed-frame counter can be used to distinguish a new result from an unchanged image.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Alert review evidence

![Figure](screenshots/alerts.png)

### Captured application view

The browser journey marked one pending item reviewed. Its underlying event remained available. This is an acknowledgement by an operator. The application never treats a reviewed item as confirmation of danger.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Event history evidence

![Figure](screenshots/events.png)

### Captured application view

The browser journey searched for person and downloaded events.csv before resetting the filter. The server exports the entire filtered selection. Each delete operation asks for confirmation and removes the linked alert.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Analytics evidence

![Figure](screenshots/analytics.png)

### Captured application view

A short demo produces sparse charts. A single nonzero period is appropriate for a single brief run. The chart renderer uses returned counts, including explicit zeroes for other calendar periods. Generating fictional historical activity would obscure this behaviour.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Camera management evidence

![Figure](screenshots/cameras.png)

### Captured application view

The default demonstration file appears as a configured source. The registration form lists unregistered files from the authorized directory. A local index can be stored without requesting hardware access. The browser walkthrough visited this screen. CRUD operations were checked through Flask.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Settings evidence

![Figure](screenshots/settings.png)

### Captured application view

These controls govern sampling, detection, motion sensitivity, duplicate suppression and retention. New metadata and notifications can be disabled. The storage panel links to history. Shortening retention prompts for confirmation because the server prunes older records immediately.

Source: local Chrome walkthrough using a temporary demonstration database, 21 December 2026.


## Testing methodology

### Separate the test questions

Use deterministic arrays and clock values to test motion and event rules. Use temporary SQLite files to test constraints, queries and authentication without touching the submitted database. Use the actual weights and a real video for the inference boundary. Use browser automation to test the complete journey.

### Positive and negative cases

A valid login should load the dashboard. A wrong password should fail. A valid clip should provide an annotated image. A missing file should stop with a message. A duplicate start should fail without disturbing the first worker. Video end and Stop should both return to inactive state.

### Reproducibility

The CLI initializes a disposable administrator. Pytest uses a fresh file per fixture. Browser automation records screenshots and asserts that the decoded stream has a positive image width. The supplied sample contains 356 frames as reported by OpenCV at 25 frames per second. Those are file properties, not a measurement of inference throughput.

### Scope of evidence

The person test asks whether any person is detected and recorded. It does not count false positives or compare box coordinates to manual labels. The unavailable-capture test simulates an error. No physical webcam was opened. The software test report gives exact commands and manual acceptance steps.


## Test cases and actual results

### Backend   /   12 passed

Initialization, session handling, rejected inputs and camera registration passed. The consent test rejected webcam start without permission. Image change and person counting passed on controlled inputs. The interval test reproduced six stored events from the four sample times.

Filters, CSV, chart totals and storage settings passed. A simulated unavailable source followed the release path. Real video produced a detected person, a JPEG stream part and a recorded event. Explicit Stop cleared the buffer. The additional natural-end and missing-file cases both returned the worker to idle. The complete final Pytest run took 55.14 seconds.

### Frontend   /   3 unit tests and 1 journey passed

Formatting, query encoding and timestamp parsing passed. Headless Chrome exercised login, navigation, sample monitoring, stop, review, search, download, mobile width and logout. The final production build completed in 25.37 seconds after splitting React and chart code.

### Integration findings

Large installation downloads needed retries. An earlier bundle warning was resolved through separate chunks. The first launcher check encountered an occupied port. The launcher now recognizes the existing Watchline development page and reuses it. The subsequent page and proxied health check passed.

### Not tested

No physical device, cross-platform acceptance, formal performance benchmark or labelled accuracy evaluation. No cases failed or were skipped in the final reported automated suites.


## Results and discussion

### Reading the evidence

A useful observation is the difference between five visible people and two events in the captured dashboard. Five is a model estimate for the most recently reported sample. Two is a historical row count under the current recording policy. The latter includes a motion event. The fact that the values differ is consistent with their definitions.

### Why chart totals differ

The test fixture generates two person, two chair and two motion records. A type distribution includes all six. The object-class distribution excludes motion and therefore sums to four. This difference is checked explicitly. The browser evidence comes from real video and is kept separate from that controlled fixture.

### Advantages

The system works with a repeatable local input, has explicit source controls and exposes an inspectable SQL history. The absence of automatic video storage limits retained detail. Individual components are small enough to explain and test separately.

### Limits of interpretation

Passing a person-presence test shows that the model path functions. It does not establish that every person is found. The browser accepts separate poll responses, so a short-lived mismatch between the image, totals and latest alert is possible. No statistical claim can be made from a single street scene.


## Limitations and privacy

### Environmental limitations

Low light, occlusion, blur, reflections and small subjects can reduce detection quality. A chair can be misclassified or missed. The motion routine can respond to shadows and camera shake. Skipping frames can omit brief events. CPU load and video decoding can slow playback.

### Consent and data minimization

Use only approved sample material or consenting participants. Keep the camera off until the operator selects it and confirms permission. The live feed itself can reveal people. Showing it on a shared screen or taking a screenshot requires care even when persistent recording is off.

### Retention and access

The database retains metadata locally by default. A label, timestamp and count can still reveal sensitive patterns. Use neutral source names, choose a short appropriate retention window and restrict file access. Exports and screenshots are independent copies. Logical deletion is not secure erasure.

### Operational boundary

The development server is intended for a single trusted laptop. The session cookie and local origin checks do not encrypt SQLite or replace operating system access controls. Do not expose these ports on a public network. Alerts require human review and must never be used as a proxy for identity, intent or wrongdoing.


## Future scope and conclusion

### A reproducible accuracy study

Prepare authorized frames with independent annotations. Define class labels, uncertain cases and an overlap threshold before evaluation. Match detections to annotations one to one. Compute precision from correct matches divided by all predictions and recall from correct matches divided by all labelled objects. Report per-class sample sizes and retain an untouched evaluation set.

### Profile the laptop

Repeat a fixed clip at 320, 416 and 640 pixels with constant sampling. Separate initial model loading from steady processing. Record latency distributions, frames processed, CPU and memory. Repeat under consistent conditions. The results could support a defensible default for the target laptop.

### Improvements to explore

Test keyboard and screen-reader workflows, add explicit export expiry reminders and investigate more robust changes under varying light. A time-of-video field could support repeatable alignment with an authorized original file without retaining new video.

### Conclusion

The project demonstrates the path from authorized input to a visible detection, a bounded metadata record and a reviewable dashboard. Functional evidence supports the local demonstration. Responsible use depends on informed permission, restrained interpretation and independent testing before any wider deployment.


## References

### Detection and image processing

[1] J. Redmon, S. Divvala, R. Girshick and A. Farhadi. You Only Look Once: Unified, Real-Time Object Detection. arXiv:1506.02640, 2015.

```
https://arxiv.org/abs/1506.02640
```

[2] Ultralytics. YOLOv8 models and usage. The implementation uses YOLOv8n weights from the official assets release.

```
https://docs.ultralytics.com/models/yolov8/
```

```
https://github.com/ultralytics/assets/releases/download/v8.3.0/yolov8n.pt
```

[3] OpenCV. Contours: Getting Started. OpenCV 4.x Python tutorials.

```
https://docs.opencv.org/4.x/d4/d73/tutorial_py_contours_begin.html
```

### Data and application behaviour

[4] SQLite. SQLite Foreign Key Support.

```
https://www.sqlite.org/foreignkeys.html
```

[5] Pallets. Flask Security Considerations.

```
https://flask.palletsprojects.com/en/stable/web-security/
```

### Demonstration footage

[6] Coverr. Big City Life.webm, 2015. Wikimedia Commons. CC0 1.0. Renamed city.webm. The dashboard preview and sample video shown in screenshots come from this file.

```
https://commons.wikimedia.org/wiki/File:Big_City_Life.webm
```

```
https://creativecommons.org/publicdomain/zero/1.0/
```


## Appendix • demonstration log

### Reproduce the demonstration

Follow installation_guide.pdf for the environment and model. Initialize an administrator once. Run the launcher and open http://127.0.0.1:5173. Select Demo · City walk, start, wait for annotations, visit Dashboard and compare the visible count with the event count. Stop and review the latest alert.

```
python -m flask --app backend/app.py auth init-admin
```

```
python scripts/start.py
```

### Record your own run

Use these fields for a new observation. Keep the supplied test evidence separate. Do not enter participant names.

Authorized source  [Enter here]
Confidence threshold  [Enter here]
Frame interval  [Enter here]
Cooldown  [Enter here]
Observed people  [Enter here]
Recorded events  [Enter here]
Failure or observation  [Enter here]
### Supporting documents

See the source guide, API reference, database guide, beginner guide, testing report and viva preparation. Editable Markdown copies accompany the PDFs. All figures are supplied separately.
