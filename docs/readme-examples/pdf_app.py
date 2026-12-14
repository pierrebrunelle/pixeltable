import pixeltable as pxt
from fastapi import FastAPI
from pixeltable.functions.document import document_splitter
from pixeltable.functions.huggingface import clip
from pixeltable.functions.uuid import uuid7
from pixeltable.serving import FastAPIRouter

TableModel = pxt.model_base()


# Step 1: Split PDFs into sentences and pages


class Documents(TableModel, name='documents'):
    # an auto-generated id as primary key
    id = pxt.Column(value=uuid7(), primary_key=True)

    # input column
    doc: pxt.Document


# CLIP embeds text and images in one vector space, so a text query finds pages too
clip_embed = clip.using(model_id='openai/clip-vit-base-patch32')


class Chunks(
    TableModel,
    name='chunks',
    base=Documents,
    # CLIP reads only the first 77 tokens of a text, so the chunks are sentences
    iterator=document_splitter(Documents.doc, separators='page,sentence', metadata='page'),
):
    # document_splitter() adds the columns 'text' and 'page'

    # we're adding an embedding index on the 'text' column
    __indexes__ = [pxt.EmbeddingIndex(text, embedding=clip_embed)]


class Pages(
    TableModel,
    name='pages',
    base=Documents,
    iterator=document_splitter(Documents.doc, separators='page', elements=['image'], metadata='page'),
):
    # with elements=['image'], document_splitter() adds the columns 'image' and 'page'

    # we're adding an embedding index on the 'image' column
    __indexes__ = [pxt.EmbeddingIndex(image, embedding=clip_embed)]


# Step 2: Serve uploads and search

api = FastAPIRouter()

# POST /documents stores the upload and returns a job URL; Pixeltable computes the rest in the background
api.add_insert_route(
    Documents, path='/documents', uploadfile_inputs=[Documents.doc], outputs=[Documents.id], background=True
)

app = FastAPI()
app.include_router(api)


# GET /search?query=... returns the 5 closest sentences and the 5 closest pages
@app.get('/search')
def search_text(query: str) -> dict[str, list[dict]]:
    c_sim = Chunks.text.similarity(string=query)
    sentences = Chunks.order_by(c_sim, asc=False).limit(5).select(Chunks.id, Chunks.page, sim=c_sim).collect()
    p_sim = Pages.image.similarity(string=query)
    pages = Pages.order_by(p_sim, asc=False).limit(5).select(Pages.id, Pages.page, sim=p_sim).collect()
    # CLIP scores text against text higher than text against images: a merged list would rank all sentences first
    return {'sentences': list(sentences), 'pages': list(pages)}
