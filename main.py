from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from contextlib import asynccontextmanager
from app.api.v1.routes import users
from app.api.v1.routes.interactions import router as interactions_router
from app.api.v1.routes.media import router as media_router
from app.api.v1.routes.subscriptions import router as subscriptions_router
from app.api.v1.routes.feed import router as feed_router
from app.storage.s3 import storage
from app.core.exceptions import DomainError

@asynccontextmanager
async def lifespan(app: FastAPI):
    await storage.init_bucket()
    yield


app = FastAPI(title="Photo API", lifespan=lifespan)

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(media_router, prefix="/api/v1")
app.include_router(subscriptions_router, prefix="/api/v1", tags=["Subscriptions"])
app.include_router(interactions_router, prefix="/api/v1", tags=["Interactions"])
app.include_router(feed_router, prefix="/api/v1")

@app.get("/", response_class=HTMLResponse)
async def render_index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")

@app.get("/login", response_class=HTMLResponse)
async def render_login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")

@app.get("/register", response_class=HTMLResponse)
async def render_register(request: Request):
    return templates.TemplateResponse(request=request, name="register.html")

@app.get("/dashboard", response_class=HTMLResponse)
async def render_dashboard(request: Request):
    return templates.TemplateResponse(request=request, name="dashboard.html")

@app.get("/public_profile", response_class=HTMLResponse)
async def get_public_profile_page(request: Request):
    return templates.TemplateResponse(request=request, name="public_profile.html")

@app.get("/search", response_class=HTMLResponse)
async def get_search_page(request: Request):
    return templates.TemplateResponse(request=request, name="search.html")

@app.get("/feed", response_class=HTMLResponse)
async def render_feed(request: Request):
    return templates.TemplateResponse(request=request, name="feed.html")

@app.exception_handler(DomainError)
async def handle_domain_error(request: Request, error: DomainError):
    return JSONResponse(status_code=error.status_code, content={"detail": error.detail})

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
