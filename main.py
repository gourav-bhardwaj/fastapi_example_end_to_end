import os
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Request, Depends, status
from fastapi.responses import RedirectResponse, FileResponse
from authlib.integrations.starlette_client import OAuth
from starlette.middleware.sessions import SessionMiddleware
from urllib.parse import urlencode
from pathlib import Path
from pydantic import BaseModel
from typing import List

load_dotenv(override=True)
app = FastAPI()

app.add_middleware(SessionMiddleware, secret_key=os.getenv('CRYPT_SECRET_KEY'))

oauth = OAuth()
oauth.register(
    name="google",
    client_id=os.getenv('OAUTH_CLIENT_ID'),
    client_secret=os.getenv('OAUTH_CLIENT_SECRET'),
    server_metadata_url=f"https://{os.getenv('OAUTH_DOMAIN')}/.well-known/openid-configuration",
    client_kwargs={
        'scope': 'openid email profile'
    }
)
client = oauth.create_client('google')
metadata = None

def require_user(request: Request):
    user = request.session.get("user")
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Not authenticated",
        )
    return user

@app.get('/')
def home(request: Request):
    user = request.session.get('user')
    if user:
        return {"message": f"Hello {user['name']}", "user_info": user}
    return {"message": "Welcome, Please nagivate to /login page"}

@app.get('/images/{icon_name}')
def static_images(icon_name: str):
    image_path = Path('static') / icon_name
    return FileResponse(
        path=image_path,
        media_type="image/png",
        filename=icon_name,
        content_disposition_type="inline"
    )

@app.get('/login')
async def login(request: Request):
    redirect_url = request.url_for('auth_callback')
    return await oauth.google.authorize_redirect(request, str(redirect_url))

@app.get('/auth/callback')
async def auth_callback(request: Request):
    try:
        token = await oauth.google.authorize_access_token(request)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Authentication Failed: {str(e)}")

    user_info = token.get('userinfo')
    if user_info:
        request.session['user'] = dict(user_info)
    return RedirectResponse(url="/")

@app.get('/logout')
async def logout(request: Request):
    global metadata
    if not metadata:
        metadata = await client.load_server_metadata()
    params = urlencode({
        "client_id": os.getenv('OAUTH_CLIENT_ID'),
        "post_logout_redirect_uri": os.getenv('POST_LOGOUT_REDIRECT_URI')
    })
    request.session.clear()
    end_session_url = metadata.get('end_session_endpoint') + f"?{params}"
    return RedirectResponse(end_session_url)

@app.get("/hello")
async def hello_world(user=Depends(require_user)):
    if hasattr(user, 'name'):
        return f"Hello, {user['name']}!"
    return "Unknown User!!"

def main():
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)


if __name__ == "__main__":
    main()
