from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel
from typing import Optional
import secrets
import string
from datetime import datetime

app = FastAPI()

url_database = {}
click_tracker = {}
user_urls={}

class URLRequest(BaseModel):
    long_url: str
    custom_code:Optional[str]= None

class URLInfo(BaseModel):
    short_code: str
    long_url: str
    created_at: str
    clicks: int

class ClickData(BaseModel):
    timestamp:str
    ip_adress: Optional[str]= None
    user_agent: Optional[str]= None

def generate_short_code(length: int =6) -> str:
    characters = string.ascii_letters + string.digits
    return ''.join(secrets.choice(characters) for _ in range(length))

def validate_url(url:str) -> bool:
    return url.startswith(('http://','https://')) 

@app.get("/")
def index():
    return {
         "name": "URL Shortener API",
         "endpoints":{
             "shortener_url": "POST / shorten",
             "redirect": "GET /{short_code}",
             "get_info": "GET/{short_code}/info",
             "get_stats": "GET / stats"

         }

    }

@app.post("/shorten")
def shorten_url(url_request: URLRequest):
    if not validate_url(url_request.long_url):
        raise HTTPException(
       status_code = status.HTTP_400_BAD_REQUEST,
       detail= "Invalid URL. Mkae sure it begins with http:// or https:// "
        )
      
    if url_request.custom_code:
        short_code = url_request.custom_code
        if short_code in url_database:
            raise HTTPException(
status_code= status.HTTP_400_BAD_REQUEST,
detail= "Custom code already in use"
            )
        else:
            short_code = generate_short_code()
            while short_code in url_database:
                short_code = generate_short_code()

                url_database[short_code] = {
                 "long_url": url_request.long_url,
                 "created_at": datetime.now().isoformat,
                 "clicks": 0
                }

                click_tracker[short_code]=[]

                return {
                    "short_code": short_code,
                    "short_url": f"http://localhost:8000/{short_code}",
                    "long_url": url_request.long_url,
                    "created_at": url_database[short_code]["created_at"]

                }
            @app.get("/{short_code}")
            def redirect_url(short_code:str):
                if short_code not in url_database:
                    raise HTTPException(
                    status_code = status.HTTP_404_NOT_FOUND,
                    detail= "Short URL not found"

                    )
                
                url_database[short_code]["clicks"] += 1

                click_tracker[short_code].append({
                   "timestamp": datetime.now().isoformat(),
                   "ip_adresses": None,
                   "user_agent":None


                })

                return{
                    "action": "REDIRECT",
                    "destination": url_database[short_code]["long_url"],
                    "message": f"Would redirect to: {url_database[short_code]['long_url']}"

                }
            @app.get("/{short_code}/info")
            def get_url_info(short_code: str):

                if short_code not in url_database:
                    raise HTTPException(
                     status_code= status.HTTP_404_NOT_FOUND,
                     detail= "Short URL not found"

                    )
                
                return URLInfo(
                     short_code=short_code,
                     long_url= url_database[short_code]["long_url"],
                     created_at= url_database[short_code]["created_url"],
                     clicks= url_database[short_code]["clicks"]
                )
            
            @app.get("/stats/overview")
            def get_stats_overview():
                total_urls = len(url_database)
                total_clicks = sum(url["clicks"] for url in url_database.values())

                #most popular URL
                most_popular = NONE
                max_clicks =0
                for code, data in url_database.items():
                    if data["clicks"] > max_clicks:
                        max_clicks= data["clicks"]
                        most_popular=code
                return{
                    "total_urls": total_urls,
                    "total_clicks": total_clicks,
                     "most_popular": {
                        "short_code": most_popular,
                        "clicks": max_clicks if most_popular else 0 
                    } if most_popular else None,
                 "urls_created_today": len([
                                             url for url in url_database.values()
                                             if datetime.fromisoformat(url["created_at"]).date()==datetime.now().date()
                                             ])
                                                }
@app.get("/stats/{short_code}/clicks")
def get_url_clicks(short_code:str):
    if short_code not in url_database:
        raise HTTPException(
            status_code = status.HTTP_404_NOT_Found,
            detail = "Short URL not Found"
        )
    return{
        "short_code": short_code,
        "total_clicks": url_database[short_code]["clicks"],
        "click_history": click_tracker.get(short_code,[])

    }
                         
                    