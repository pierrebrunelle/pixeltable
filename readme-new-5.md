<picture>
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/pixeltable/pixeltable/main/docs/_hero/logo-dark.svg">
  <img alt="Pixeltable" src="https://raw.githubusercontent.com/pixeltable/pixeltable/main/docs/_hero/logo-light.svg" width="40%">
</picture>

# Pixeltable: a database and orchestration system for generative and physical AI


[**Quickstart**](https://docs.pixeltable.com/overview/quick-start) |
[**Documentation**](https://docs.pixeltable.com/) |
[**CLI**](https://docs.pixeltable.com/platform/cli) |
[**Cloud**](https://docs.pixeltable.com/cloud) |
[**Discord**](https://discord.gg/QPyqFYx2UN) |
[**For agents**](https://www.pixeltable.com/get-started.md)

[![License](https://img.shields.io/badge/License-Apache%202.0-0530AD.svg)](https://opensource.org/licenses/Apache-2.0)
[![tests status](https://github.com/pixeltable/pixeltable/actions/workflows/pytest.yml/badge.svg)](https://github.com/pixeltable/pixeltable/actions/workflows/pytest.yml?query=branch%3Amain)
[![pip-install-tests status](https://github.com/pixeltable/pixeltable/actions/workflows/pip-install-tests.yml/badge.svg)](https://github.com/pixeltable/pixeltable/actions/workflows/pip-install-tests.yml?query=branch%3Amain)
[![stress-tests status](https://github.com/pixeltable/pixeltable/actions/workflows/stress-tests.yml/badge.svg)](https://github.com/pixeltable/pixeltable/actions/workflows/stress-tests.yml?query=branch%3Amain)
[![PyPI Package](https://img.shields.io/pypi/v/pixeltable?color=4D148C)](https://pypi.org/project/pixeltable/)
[![Python](https://img.shields.io/pypi/pyversions/pixeltable)](https://pypi.org/project/pixeltable/)

## What can I do with Pixeltable

- **Backends for generative AI apps**
  - chat with your videos and documents, agents with tools and memory, AI image and
    video generation, structured data from PDFs and scans, each served over HTTP from one Python file


- **Dataset curation and evals for ML**
  - model and prompt evals with LLM judges, golden sets from production traces,
    synthetic fine-tuning data, versioned training sets for PyTorch

## What is Pixeltable

- **Multi-user, transactional database management system**
  - Just like Postgres, Pixeltable gives you tables, transactions, atomicity, and queries.


- **Media and document column types**
  - Pixeltable also supports video, audio, images, documents, and arrays, in addition to the standard types you find
    in other database systems, and it understands external media data (eg, videos in S3) and transparently handles
    all file and object store operations.


- **Complex orchestration logic via computed columns and views**
  - Your workload probably requires things like model inference, video/audio/image transformations, or document
    chunking. Pixeltable lets you capture this as part of your data schema.


- **Fully extensible with custom logic**
  - You can add any kind of data/media transformation, external API service, and even chunking algorithm, through
  user-defined functions, user-defined aggregates, and user-defined iterators.
  

- **Open source and free to use locally**
  - Pixeltable is open source, built by the co-creators of Apache Parquet and Apache Impala. It runs locally on its
    own PostgreSQL instance, and [Pixeltable Cloud](https://docs.pixeltable.com/cloud) runs the same code as a
    hosted service.


## What's included

- **Integrations for all popular inference providers and Hugging Face models**
  - Pixeltable comes pre-packaged with integrations for [Anthropic](https://docs.pixeltable.com/sdk/latest/anthropic),
    [OpenAI](https://docs.pixeltable.com/sdk/latest/openai),
    [Together.ai](https://docs.pixeltable.com/sdk/latest/together), [FAL](https://docs.pixeltable.com/sdk/latest/fal),
    ... ([and 21 more](https://docs.pixeltable.com/integrations/frameworks)) as well as a large number of
    [Hugging Face model classes](https://docs.pixeltable.com/sdk/latest/huggingface).


- **Comprehensive functionality for images, videos, audio, and documents**
  - Pixeltable includes integrations of the most popular Python packages for media-related functionality
    ([PIL](https://docs.pixeltable.com/sdk/latest/image), [ffmpeg/pyav](https://docs.pixeltable.com/sdk/latest/video),
    [pyscenedetect](https://docs.pixeltable.com/howto/cookbooks/video/video-scene-detection)).
  - Comes with built-in [document chunking](https://docs.pixeltable.com/sdk/latest/document#iterator-document_splitter),
    [video](https://docs.pixeltable.com/sdk/latest/video#iterator-video_splitter) and
    [audio](https://docs.pixeltable.com/sdk/latest/audio#iterator-audio_splitter) segmentation,
    [video frame extraction](https://docs.pixeltable.com/sdk/latest/video#iterator-frame_iterator).


- **AI-optimal developer experience**
  - Pixeltable's [type safety](https://docs.pixeltable.com/platform/type-system) provides guardrails that prevent the
    most common operational failures
  - low-latency [CLI](https://docs.pixeltable.com/platform/cli) for fast
    [agentic iteration](https://docs.pixeltable.com/overview/building-pixeltable-with-llms)
  - all [UDFs/UDAs](https://docs.pixeltable.com/platform/udfs-in-pixeltable)
    [discoverable via the CLI](https://docs.pixeltable.com/platform/cli#functions)
  

- **Native [Python SDK](https://docs.pixeltable.com/sdk/latest/pixeltable)**
  - Similar to SQLAlchemy and Pydantic, Pixeltable's
    [class-based table declarations](https://docs.pixeltable.com/platform/cli#the-file) are compact and intuitive.
    [Queries](https://docs.pixeltable.com/tutorials/queries-and-expressions) are constructed programmatically, similar
    to SQLAlchemy.


- **Native Typescript SDK**
  - Pixeltable's Typescript SDK offers the full functionality of the Python SDK, also with class-based schemas.


## Gen AI application examples

Pixeltable lets you create serving backends for online applications that deal with media data and/or have
complex orchestration logic:
- Create table structures, custom logic, and HTTP services programmatically, in Python source files.
- Use the CLI to create tables in your database and start and stop services, from the source files.

Pixeltable syntax is very compact, and we can implement each of the sample applications in a single source file
that ties together the data schema, custom logic, and services.

<details>
<summary><b>Example 1: indexing a video database</b></summary>

We're creating a serving system for an application that allows users to upload videos and
search them via text or image similarity.  The steps:
- Create a table to store user videos and do audio extraction and transcription on them
- Add materialized views on top of that table for a) sentence splitting and indexing and b) frame extraction and
  indexing
- Add a service with endpoints for video file upload and search
- Use the CLI to create physical tables in the db and start the service

### Step 1: Transcribe videos

**Audio extraction and model inference as computed columns**
- When inserting a row into the `Videos` table, you only pass in the video (as a local file path or URI).
- Pixeltable then extracts its audio, runs Whisper on the audio and stores both results in the row.

```python
import pixeltable as pxt

# Pixeltable comes with a large library of built-in model inference and media-related functions
from pixeltable.functions import whisper
from pixeltable.functions.uuid import uuid7
from pixeltable.functions.video import extract_audio

TableModel = pxt.model_base()

class Videos(TableModel, name='videos'):
    # an auto-generated id as primary key
    id = pxt.Column(value=uuid7(), primary_key=True)
    
    # input column
    video: pxt.Video
    
    # output columns
    audio = extract_audio(video, format='mp3')
    transcript = whisper.transcribe(audio, model='base.en')
```

### Step 2: Index sentences and frames

**Automatically updated views**
- `Sentences` has one row per sentence of each transcript
- `Frames` has one row per second of video
- When inserting, updating or deleting rows in the `Videos` table, Pixeltable automatically keeps the `Sentences`
  and `Frames` views in sync.
- This includes updating the embedding indexes created in the views, so there is no need for a separate vector db.

```python
from pixeltable.functions.huggingface import clip

# string_splitter and frame_iterator are used to create views;
# users can also create custom iterators for complex structure transformations ("chunking")
from pixeltable.functions.string import string_splitter
from pixeltable.functions.video import frame_iterator

# CLIP embeds text and images in one vector space, so a text query finds frames too
clip_embed = clip.using(model_id='openai/clip-vit-base-patch32')

class Sentences(
    TableModel,
    name='sentences',
    base=Videos,
    iterator=string_splitter(Videos.transcript.text, separators='sentence'),
):
    # string_splitter() adds a column named 'text'
    
    # we're adding an embedding index on the 'text' column
    __indexes__ = [pxt.EmbeddingIndex(text, embedding=clip_embed)]
    

class Frames(TableModel, name='frames', base=Videos, iterator=frame_iterator(Videos.video, fps=1)):
    # frame_iterator() adds a column named frame
    
    # we're adding an embedding index on the 'frame' column
    __indexes__ = [pxt.EmbeddingIndex(frame, embedding=clip_embed)]
```

### Step 3: Serve uploads and search

**Generated routes** `FastAPIRouter` is a FastAPI `APIRouter` that creates routes from your tables and queries. Your
own FastAPI handlers can also query the tables directly.


```python
from fastapi import FastAPI
from pixeltable.serving import FastAPIRouter

api = FastAPIRouter()

# POST /videos stores the upload and returns a job URL; Pixeltable computes the rest in the background
api.add_insert_route(Videos, path='/videos', uploadfile_inputs=[Videos.video], outputs=[Videos.id], background=True)

app = FastAPI()
app.include_router(api)

# GET /search?query=... merges the 5 closest sentences and the 5 closest frames, most similar first
@app.get('/search')
def search_text(query: str) -> list[dict]:
    s_sim = Sentences.text.similarity(string=query)
    # this query returns Sentences.id, which is the 'id' column of the 'Videos' base table
    sentences = Sentences.order_by(s_sim, asc=False).limit(5).select(Sentences.id, sim=s_sim).collect()
    f_sim = Frames.frame.similarity(string=query)
    frames = Frames.order_by(f_sim, asc=False).limit(5).select(Frames.id, sim=f_sim).collect()
    return sorted(list(sentences) + list(frames), key=lambda row: row['sim'], reverse=True)
```

### Step 4: Create the table structures and start the service

You need Python 3.11 or later and the `ffmpeg` command-line tool, which Whisper uses to read audio. Whisper and CLIP
run locally, so there's no API key to set. From the folder with `app.py`, run:

```bash
pip install -U 'pixeltable[serve]' openai-whisper transformers spacy
python -m spacy download en_core_web_sm   # string_splitter() splits sentences with this model
pxt init                                  # makes this folder a project
pxt schema update app.py my_app           # creates the table, the two views and their indexes
```

Then start the service. Replace `PORT` with the printed port and `talk.mp4` with your video:

```bash
pxt service update app.py my_app    # starts the service and prints its URL
curl -F video=@talk.mp4 http://127.0.0.1:PORT/videos
# {"id": "...", "job_url": "http://127.0.0.1:PORT/_pxt/jobs/..."}
curl 'http://127.0.0.1:PORT/search?query=pricing'
# [{"id": "...", "sim": ...}, ...]
```

The upload returns before the transcription is done. Run `curl` on the `job_url` to see the job's status.

</details>

## Why use Pixeltable to build Gen AI application services

- **A minimal stack to own**
  - Just like Postgres hides the complexity of transactional index updates and a write-ahead log from its users,
Pixeltable ties together all the data infrastructure needed to run application backends (and that you don't want to 
deal with anyway): transactional
storage, structured and unstructured data, auto-scaling services, an observability and monitoring layer.

  - The alternative is to have your coding agent generate a large amount of glue code to connect a number of disparate
infrastructure pieces. Generating that code is easy, but making sure it actually works and maintaining it is not.


- **Pixeltable gives you minimal request latency through optimal parallelism.**
    - The Pixeltable runtime understands your request's computational graph and all its dependencies, and is able to
orchestrate all steps in an optimal manner, with maximal overlap and pipelining.


## ML example: scoring images in bulk

**Scripts and notebooks** Pixeltable tables also work without a service. Here, a script scores photos with your own
PyTorch model in batches of 32 and turns the best photos into a PyTorch training set.

<details>
<summary><b>Show the code</b></summary>

```python
# photos.py
import PIL.Image
import pixeltable as pxt
import torch
from pixeltable.func import Batch
from torchvision.transforms.functional import to_tensor

model = torch.load('/models/quality.pt', weights_only=False).eval()  # your own PyTorch model

@pxt.udf(batch_size=32)
def rate_quality(images: Batch[PIL.Image.Image]) -> Batch[float]:
    batch = torch.stack([to_tensor(img) for img in images])
    return model(batch).squeeze(1).tolist()

TableModel = pxt.model_base()
class Photos(TableModel, name='photos'):
    image: pxt.Image
    quality = rate_quality(image.convert('RGB').resize((224, 224)))
```

```bash
pxt schema update photos.py photos  # creates the table
```

```python
from photos import Photos, TableModel

TableModel.bind_all('photos')
# photos.csv lists image URLs, such as s3:// URLs; Pixeltable fetches and scores each image
Photos.insert('photos.csv', source_format='csv')
good = Photos.where(Photos.quality > 0.8)
dataset = good.select(image=Photos.image.resize((224, 224))).to_pytorch_dataset()
```

After you retrain the model, `Photos.recompute_columns('quality')` scores every photo again.

</details>

## Why use Pixeltable for ML

- **Automatic observability**
  - Computed columns in Pixeltable record the recipe for how a piece of derived data (eg, the score of a model's output
or a particular image transformation) is created, and also where it lives.

  - The alternative, a bunch of scripts and pile of data files with suggestive names like 'experiment_17.json', quickly gets
out of hand.


- **Easy data sharing within a team**
  - A Pixeltable table comprises all structured/tabular data, all unstructured/media data, and, crucially, all of the
metadata needed to make sense of a data set. It can be shared with anyone on your team by turning it into a hosted
table in Pixeltable Cloud (available from the free tier).

  - The alternative, a gzipped archive of a CSV plus a bunch of media/text files plus a script to reassemble everything
into a working system, is messy and error-prone.


- **Automatic data and schema versioning**
  - Pixeltable automatically keeps track of all data changes - adding more derived data and also adding more data samples -
and lets you inspect the version history and also revert your most recent changes.



## When not to use Pixeltable

- **You need a drop-in replacement for Postgres.**
  - If Postgres fits your data and your application doesn't compute much of it with models, stay with Postgres or a hosted
Postgres service.


- **You need an analytical database.**
  - Pixeltable runs models over large datasets, but TPC-DS-style queries that scan and aggregate billions of rows belong
in a data warehouse.


- **You need to control the exact path of every byte through your system**  
  - Pixeltable gives you complete control over your application/domain logic, but comes with its own set of components for
storing and indexing table data and creating serving endpoints.


- **You need custom UDFs with exactly-once semantics**
  - An example would be a UDF that makes a deposit to a user's bank account. This is best handled by a workflow system
  such as Temporal.

## FAQ

<details>
<summary>Do I have to replace my Postgres database?</summary>

No. Pixeltable runs next to your existing database, and the two aren't connected: you move data between them as
between any two databases. `pxt.io` imports SQL query results, CSV, Parquet and other formats, and `export_sql()`,
`export_parquet()` and `to_pytorch_dataset()` copy a table or query out.

</details>

<details>
<summary>Where is my data stored?</summary>

Locally, the first `pxt` command starts a background process with Pixeltable's own PostgreSQL. Media files go to local
disk or to your own S3, GCS or Azure bucket. Media columns also accept URLs, such as `s3://` URLs: Pixeltable keeps the
reference and downloads the file into a local cache when it needs it.
[How it works](https://docs.pixeltable.com/overview/how-it-works#the-catalog)

</details>

<details>
<summary>How do I use my own Anthropic/OpenAI/... account to make inference calls?</summary>

Pixeltable calls each provider's API directly with your key, so the provider bills your account. Locally, set the
provider's environment variable, such as `OPENAI_API_KEY` or `ANTHROPIC_API_KEY`, before the first `pxt` command. Or
add `api_key = '...'` to the provider's section of `~/.pixeltable/config.toml`, such as `[openai]`. On Pixeltable
Cloud, store the key as a secret: `pxt secret set pxt://myorg OPENAI_API_KEY=sk-...`.
[Configuration](https://docs.pixeltable.com/platform/configuration) lists the variable for each provider.

</details>

<details>
<summary>How do I run it in production?</summary>

`pxt schema update app.py my_app` creates the tables in `app.py`, and `pxt service update app.py my_app` starts the
services. You can run the same app on your own servers, inside your own FastAPI app, or on Pixeltable Cloud, which
scales the services for you. [Self-hosting](https://docs.pixeltable.com/howto/deployment/overview)

</details>

<details>
<summary>How does this scale?</summary>

(missing text)

</details>

<details>
<summary>What happens when a model call fails?</summary>

By default, the whole insert fails and stores nothing. With `insert(..., on_error='ignore')`, Pixeltable stores the
rows and records the error in the failed cell, and `pxt recompute --errors-only` reruns just those cells. API calls
stay within the provider's rate limits, and Pixeltable retries rate-limit errors.
[When computed columns run](https://docs.pixeltable.com/overview/how-it-works#when-computed-columns-run)

</details>


<details>
<summary>What does adding a model column cost?</summary>

Adding a model column to a table with data calls the model once for every existing row. `pxt schema diff` lists the
changes before `pxt schema update` applies them. After you change a column's definition, `pxt recompute` reruns it and
the columns that depend on it.

</details>


## Contributing

Bug reports and PRs are welcome: [CONTRIBUTING.md](https://github.com/pixeltable/pixeltable/blob/main/CONTRIBUTING.md). Questions go to [Discord](https://discord.gg/QPyqFYx2UN) or [GitHub Discussions](https://github.com/pixeltable/pixeltable/discussions). Pixeltable is Apache 2.0.
