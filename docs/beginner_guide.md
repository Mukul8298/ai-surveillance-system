# Learn AI-Based Smart Surveillance System from Zero

## What can a computer see?

### A picture is an array of numbers

Think of a picture as a mosaic. Each tile is a pixel. A colour pixel has three channel values. OpenCV normally puts blue first, followed by green and red. A video is an ordered stack of these mosaics. One picture in that stack is a frame.

### Intelligence, learning and vision

Artificial intelligence is a broad name for software that performs tasks such as recognizing objects. Machine learning is one approach. A training algorithm adjusts numbers called weights using examples. A model is the learned computation with those weights. Computer vision is the field concerned with interpreting images and video. Some vision methods use machine learning. Others use straightforward arithmetic.

### Two questions about one picture

Our trained detector asks which visible regions resemble known categories. A separate motion rule asks which regions have changed since the previous sampled frame. A person can stand still. A moving shadow can change the picture without a person entering. Each question therefore needs a different method.

### Try it

Pause on an authorized street scene. Mark the people you can see on paper. Would two observers mark the same partly hidden figure? Even a human reference can need an agreed rule. This matters when measuring an AI system.


## From pixels to predictions

### Classification and detection

A classifier can say a scene contains a person. An object detector gives a location as well. Draw the smallest rectangle around each object. This bounding box can be represented by two opposite corners. A label names a category. The confidence score expresses the model’s support for that detection. A score of 0.8 does not guarantee 80 percent accuracy.

### YOLO

You Only Look Once is a family of detectors that predict boxes and class scores from an image. The project uses a lightweight pretrained model called YOLOv8n. Pretrained means another team has already trained it. Inference means running those learned weights on a new image. The application selects five general categories.

### Work through a frame

Suppose the detector proposes person 0.86, person 0.32 and bottle 0.76. With confidence set to 0.40, one person and one bottle remain. Lowering the threshold to 0.30 can admit the second person. The example explains the threshold only. It does not certify either detection.

### Try it

Run the same video at two thresholds. Record the time and compare the same scene. If you compare different frames, the changing scene could explain a different count.


## Motion without machine learning

### Remove colour and smooth

OpenCV is a library of image processing tools. NumPy stores the pixel arrays it works with. To compare brightness, the motion routine scales each sampled frame to 320 by 180 and turns it into one grayscale channel. Gaussian blur averages nearby values with more weight near the centre. This reduces tiny fluctuations.

### Compare two moments

Take the absolute difference. If a pixel changes from 40 to 90 the change is 50. The reverse change is also 50. Thresholding lights up pixels whose change exceeds 22. Dilation expands these patches to join close neighbours. A contour traces the outside of a patch. Its area is compared to a minimum.

### Why sensitivity matters

A threshold of 600 square pixels rejects many small patches. Lowering it makes smaller regions count as movement. Camera vibration and sudden lighting changes can create large patches. The first frame only supplies a reference. The next sampled frame makes the first comparison possible.

### Try it

Read backend/ai/motion.py. Follow previous from None to the first grayscale array. Explain why drawing boxes before this calculation could create artificial motion.


## A pipeline is a sequence of handoffs

![Figure](diagrams/ai_flow.png)

### Python modules

A module is a Python file whose names can be imported by another file. A function accepts inputs and returns a result. A class groups behaviour and state, like the previous frame held by Motion. The worker imports a counter, a detector and a recorder.

```
from ai.counter import count_people
```

```
count_people([("person", 0.92), ("bottle", 0.77)])
```

Run these lines in a Python shell from backend. The answer is 1. Scores were already filtered during inference. Calling the function again does not add to a running total.

### Frame sampling

Processing every third input reduces the number of expensive predictions. An event entirely between samples can be missed. Higher resolution can help with small objects but costs computation.


## The browser and the server

### Two roles

The frontend is the interface a person sees. The backend owns the model, files and database. Think of a library desk. The reader asks for information at the desk. The desk uses an internal catalogue and returns the result. The reader does not edit the catalogue file.

### A request and a reply

HTTP describes how a client sends a method, a path, headers and sometimes a body. A server returns a status code and content. A REST-style API gives resources predictable addresses. GET reads, POST creates or starts, PUT updates, PATCH changes a field and DELETE removes.

### JSON is a data format

JSON uses keys and values. A number is written without quotes. A string has quotes. true is a boolean and null means no value. Flask maps a returned Python dictionary to a JSON response. Browser fetch obtains that response asynchronously.

```
GET /api/health
```

```
{"ok":true}
```

### Try it

Start Flask and open its health URL. Then request /api/events without signing in. Compare the status codes. The first route is public. Session checks protect the second.


## Following a React click

![Figure](diagrams/sequence.png)

### React

A component is a reusable function that describes part of a page. Props supply inputs from its parent. State holds changing information. An effect can synchronize a component with an external service, such as periodically asking for worker status.

### Flask

A route connects a request path and method to a Python function. When Start monitoring is clicked, React sends a camera ID. Flask validates the session and source, then launches the work in another thread. A 202 response means the work has been accepted. Watch the status message to know whether a frame arrived.

### Two kinds of response

The image element reads a sequence of JPEG parts. Charts read JSON numbers. Keeping these separate avoids packing an entire movie into every request for statistics.


## A table is a set of records

![Figure](diagrams/er.png)

### Keys

A database table has named columns and rows. A primary key is the row’s identifier. A foreign key points to a related row. SQLite keeps the database in a local file. The alert’s event_id points to an event. It cannot point to a nonexistent event with foreign keys enabled.

### CRUD

Create a camera, read the camera list, update a label and delete the camera. Those four operations are called CRUD. Here an event keeps its original camera label even after removal. Deleting an event removes its linked alert.

### Try it

Find a review row in Alerts. Mark it reviewed and return to Analytics. Changing the review status does not create a new event or remove the original one.


## Testing a complete application

### Test a small rule first

A unit test compares one calculation with an expected result. Feed two person labels and one chair into count_people. An answer of two confirms this example. It says nothing about how well the model recognizes chairs.

### Test a connection next

An integration test checks components together. The Flask test client sends requests without opening a browser. A temporary SQLite file keeps test records away from your database. One test also opens the real sample clip, runs the model and checks a JPEG response.

### Test a user journey

A browser test signs in, navigates pages, starts the clip and reviews a result. It can reveal a broken button that a Python test never sees. A physical camera still needs separate permission and hardware checks.

### Explain the result

A scene with two people can produce a single person event for that sample. After the cooldown it can produce another event, even if nobody new arrived. Events measure recorded activity. They cannot establish unique visitors, identity or intent.

### Final exercise

Disable metadata storage, start the sample and observe the frame counter. Compare event totals before and after. Re-enable storage for another run. Explain which step changed and why old rows remain.
