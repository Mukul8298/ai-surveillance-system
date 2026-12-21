# Viva preparation • 84 questions and answers

## Basic • the project

### 01   Why did you choose this project?

It connects a visible AI result to a web interface and a database. A short authorized video lets me explain every stage.

### 02   What is the main objective?

Show current estimates and keep a limited history for review on one laptop.

### 03   What is artificial intelligence?

Software performing a task such as recognizing a visual category that normally requires interpretation.

### 04   What is machine learning?

A method of fitting a model to examples. Learned weights are later used to make predictions on new inputs.

### 05   What is computer vision?

The field that extracts information from images and video. Both object detection and frame differencing belong to it.

### 06   What is a frame?

One image in the sequence that makes up a video.


## Basic • vision vocabulary

### 07   What is OpenCV?

A computer vision library. Here it opens the source, resizes pixels, measures change, draws annotations and encodes JPEGs.

### 08   What is NumPy?

A Python library for numerical arrays. OpenCV frames are arrays of pixel values.

### 09   What is YOLO?

You Only Look Once is a family of object detectors that predict locations and classes in an image.

### 10   Why choose YOLOv8n?

It is a small pretrained variant that can run on the CPU. Its actual speed depends on hardware and settings.

### 11   What does pretrained mean?

The weights were learned before this project. I use the released weights directly.

### 12   What is inference?

Passing a new image through the model to obtain predictions without updating the weights.


## Basic • interpreting detections

### 13   What is object detection?

It answers what objects are visible and where they are in a frame.

### 14   What is a bounding box?

A rectangle around an estimated object. This project draws it using two corner coordinates.

### 15   What is a confidence score?

A model score for a particular detection. It is different from a benchmark accuracy measured across a labelled dataset.

### 16   What classes are enabled?

Person, backpack, bottle, chair and laptop. Motion is computed by a separate rule.

### 17   How do you count people?

Count accepted boxes whose class is person in the current sampled frame.

### 18   Why can five visible people produce one event?

The recorder groups same-class detections. One person row can store a person_count of five.


## Basic • application layers

### 19   What is the frontend?

The browser code that displays controls, frames, charts and feedback.

### 20   What is the backend?

The Python service that handles access, vision work and database operations.

### 21   Why use Flask?

It connects Python functions to HTTP routes and makes the existing vision code accessible to a browser.

### 22   What is React?

A UI library that builds screens from components and renders changes when their data changes.

### 23   What is Vite?

The frontend development server and build tool. It also forwards local API calls to Flask.

### 24   Why use Tailwind CSS?

It provides utility classes for spacing, responsive behaviour and layout alongside the project’s custom styling.


## Basic • storing information

### 25   Why SQLite?

It is a local relational database stored in a file. A single-user demonstration needs no separate database server.

### 26   What is a table?

Rows with named columns and rules for values. Each event row describes an observation.

### 27   What is a primary key?

A value that identifies one row. The event ID is a primary key.

### 28   What is a foreign key?

A reference between tables. alerts.event_id points to detection_events.id.

### 29   What does CRUD mean?

Create, read, update and delete. I can demonstrate all four with source registration, listing, renaming and removal.

### 30   What is an alert?

An optional review entry linked to an event. It makes no claim about a person’s intentions.


## Intermediate • the video pipeline

### 31   How is a source opened?

After validation the worker passes a local path or numeric webcam index to OpenCV VideoCapture.

### 32   How is webcam permission obtained?

A confirmation appears for each start. Flask checks the consent flag and the operating system may separately ask permission.

### 33   What is frame sampling?

Only selected input frames receive expensive processing. Every third input is the default.

### 34   Why resize frames?

Smaller images reduce work. Small or distant objects may also become harder to detect.

### 35   What is the default inference size?

416 pixels is requested from the model. The displayed image can have a different size.

### 36   Why use one background thread?

Frame reading and inference can take time. The browser still needs status, history and Stop responses.


## Intermediate • motion

### 37   Why convert to grayscale?

It allows the routine to compare a single brightness channel at each pixel.

### 38   Why apply Gaussian blur?

It smooths small fluctuations before comparing frames.

### 39   How do frame differences work?

Take the absolute brightness change at each pixel between the current and previous sampled images.

### 40   What is thresholding?

Here a change above 22 becomes white in a binary mask. Other changes become black.

### 41   What is a contour?

An outline of a connected region. OpenCV estimates the area enclosed by each external contour.

### 42   How can motion sensitivity be changed?

Lower the minimum contour area to accept smaller changed patches. This can increase false positives.


## Intermediate • HTTP and state

### 43   What is a REST API?

A resource-oriented interface that uses HTTP methods and paths to exchange representations such as JSON.

### 44   How does React fetch data?

api.js uses fetch through the local /api proxy. It awaits JSON and throws a readable error if the request fails.

### 45   What is JSON?

A text representation of objects, arrays and primitive values. It carries settings and event data.

### 46   What does HTTP 202 mean here?

A start request was accepted. The browser still needs to observe whether the first frame arrives.

### 47   How does the video reach React?

A Flask response yields JPEG parts. A browser image element displays successive parts of the stream.

### 48   What does useData clean up?

It clears the next timer and ignores results from a superseded effect after a route or query change.


## Intermediate • event processing

### 49   How is an event created?

The recorder collects labels and motion, checks storage and cooldown rules, then inserts metadata with bound SQL values.

### 50   How are repeat rows controlled?

One session keeps the last recorded time per class. The default interval is ten seconds.

### 51   Which confidence is stored for several people?

The strongest accepted person score is saved. The count still includes all accepted person boxes.

### 52   Why does a motion event have no confidence?

The contour rule produces a boolean. It has no YOLO score to attach.

### 53   Does disabling alerts disable events?

No. New event rows can continue while notification creation is off.

### 54   What happens when metadata storage is off?

The recorder exits before writing either an event or an alert. Live estimates continue.


## Intermediate • SQL and analytics

### 55   Why use parameterized SQL?

SQL structure stays fixed while user-supplied values are bound separately.

### 56   What does an index do?

It gives SQLite an additional search structure. The time index can help locate a date range.

### 57   Why is event_id unique in alerts?

The application creates at most one review item per event.

### 58   What happens when a camera is deleted?

Its historical camera_id becomes null. The saved camera_name remains readable.

### 59   What happens when an event is deleted?

The database cascades deletion to the linked alert. This operation requires confirmation in the UI.

### 60   Why do category and type totals differ?

The category chart omits motion. The type chart includes motion, person and object events.


## Advanced • reliability

### 61   Why use a monotonic clock?

It measures elapsed seconds without depending on wall-clock adjustments. Calendar timestamps are stored separately.

### 62   Why enable foreign keys for every connection?

SQLite foreign key enforcement is a connection setting. Each new connection must request it.

### 63   Why use a transaction for event and alert?

The pair should commit together. If the alert insert fails the event must roll back too.

### 64   Why keep only the most recent JPEG?

A slow viewer can consume a newer image without building a growing queue of old images.

### 65   Why join a thread outside the lock?

The worker needs that lock for cleanup. Holding it while waiting could delay or block the worker.

### 66   What happens at the end of a video?

A failed read after successful file frames ends the session. Cleanup releases capture and resets the live state.


## Advanced • testing

### 67   What is a unit test?

A focused check of one rule, such as counting two person labels in a small input list.

### 68   What is an integration test?

A check of cooperating parts. A Flask request can insert data and return results from a temporary SQLite file.

### 69   Which test used the real model?

test_real_video opened the bundled clip, found a person, read a JPEG part, checked a person event and stopped. test_video_end also used the clip.

### 70   What did the browser journey check?

Sign-in, navigation, sample stream, stop, review, search, CSV download, mobile width and sign-out.

### 71   Was physical webcam capture tested?

No. Registration and consent rejection were checked. Device permission, real video and disconnection need an authorized hardware test.

### 72   Why is detection accuracy unknown?

A functional run lacks a labelled reference set and agreed matching criteria. One visible box cannot establish accuracy.


## Advanced • privacy and limitations

### 73   How is the password protected?

Werkzeug stores a salted hash and checks the supplied password against it. No default password is distributed.

### 74   What is the session cookie for?

It lets Flask verify the signed login state on later requests. Signing does not make its contents secret.

### 75   What privacy risks remain?

Live viewing, labels, timestamps, exported records and screenshots can expose context. Protect them and choose a short retention period.

### 76   Why can lighting create motion?

A brightness change can affect enough pixels to form a large contour even when objects are still.

### 77   What are false positives and false negatives?

An extra detection is a false positive. A missed reference object is a false negative under an agreed matching rule.

### 78   Does the application recognize identities?

No. It stores class labels and counts without associating detections with named people.


## Advanced • design choices

### 79   Why avoid multiple Flask worker processes?

Each would own different in-memory capture state and a separate signing key. This design expects a single process.

### 80   Why might a chart briefly disagree with the feed?

Separate requests capture different moments. A new frame may arrive between the image and statistics responses.

### 81   How would you measure precision and recall?

Match predictions to labelled objects once each. Precision divides correct matches by predictions. Recall divides them by reference objects.

### 82   How would you test CPU performance?

Keep the clip and hardware fixed. Vary resolution and sampling, separate startup time and report latency, throughput and memory.

### 83   What happens when the browser closes?

Without status heartbeats the worker stops after the timeout on a later loop check. Explicit Stop is preferable.

### 84   What would you improve first?

Measure detection quality and playback cost on authorized examples. Use those results to tune defaults and validate more camera devices.


## Three-minute introduction

### 0:00–0:45   Motivation

Good morning. My project is an AI-based smart surveillance system for controlled classroom demonstrations. I started with a simple question. When five people appear in a picture, should the dashboard show five people, five events or both? The answer depends on what we are measuring. A person count describes a single sampled image. An event represents something the application decided to record. My project makes that distinction visible throughout the interface.

### 0:45–1:30   The pipeline

The administrator chooses an authorized local video or explicitly permits a webcam. OpenCV reads frames. A lightweight pretrained YOLO model predicts boxes for people, chairs, bottles, backpacks and laptops. I count accepted person boxes in one frame. A separate motion routine compares brightness changes in two samples. It smooths the images, thresholds their difference and measures the area of changed patches. This explains why a stationary person can still be visible without a motion alert.

### 1:30–2:15   Integration

A Python worker handles the expensive video operations. Flask serves the latest annotated image and answers requests for status and history. To avoid inserting the same observation on every frame, the recorder groups predictions by class and applies an interval. SQLite keeps the resulting metadata. A React dashboard displays the current estimate and historical charts. The operator can review an alert, filter events, export a selection and control how long records are kept.

### 2:15–3:00   Evidence and scope

The test run included twelve passing backend cases, three frontend unit checks and a browser journey with the actual sample clip. These establish that the parts work together in the test environment. They do not establish model accuracy. The physical webcam still needs a separate consent-based check. Lighting, occlusion and frame sampling can all affect the estimates. The application does not identify anyone or predict intentions. I will now show the sample, compare the current count to the event history and demonstrate the review controls.


## Five-minute demonstration

### Before presenting

Use a disposable account and the bundled video. Load the model once before the presentation if startup is slow. Explain that earlier practice events may remain. Keep the physical webcam off.

### 0:00–1:00   Sign in and set a baseline

Show the local address. Sign in without exposing the password. Point to the configured source, active count and total stored events. Say, “The preview is labelled as a sample. The active count tells us whether a capture worker is producing frames.” Note the starting event total.

### 1:00–2:00   Start the authorized clip

Open Live monitoring. Select Demo · City walk. Identify the confidence threshold and resolution. Start monitoring. Wait for a processed image. Point to a rectangle, its person label and its score. Compare the people estimate to the visible scene. If the clip finishes early, say why the worker stopped and start a second pass.

### 2:00–3:00   Explain event timing

Visit Dashboard. Explain that several people in one sample can produce one person event. Motion is a separate rule. Return to Live monitoring and stop if still running. Point out that the current count returns to zero while history survives. Never promise a particular count before seeing this run.

### 3:00–4:00   Review and export

Open Alerts, filter pending items and acknowledge one. Explain that review records a human action. In Event history search for person and point out the camera label, count and strongest score. Export the filtered CSV. Clear the filter and compare a motion row, which has no model confidence.

### 4:00–5:00   Close the loop

Show Analytics. A short run can occupy just one hour. Explain why the category chart omits motion. In Settings identify sampling, event interval, retention and metadata controls. Avoid shortening retention during the presentation. Return to Dashboard, verify capture has stopped and sign out. End by explaining that the test proves a working pipeline and that model accuracy needs a separate labelled study.
