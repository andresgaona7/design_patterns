from abc import ABC, abstractmethod
from dataclasses import dataclass

@dataclass(frozen=True)
class HttpRequest:
    method:str
    path: str 
    params: dict
    header: dict
    body: str
    

class RequestBuilder(ABC):
    @abstractmethod
    def method(self, method:str) -> RequestBuilder:
        """Add a method"""
    
    @abstractmethod
    def path(self, path:str) -> RequestBuilder:
        """Add a path"""
    
    @abstractmethod
    def query_param(self, key:str, value:str) -> RequestBuilder:
        """Add parameters"""
        
    @abstractmethod
    def header(self, key:str, value:str) -> RequestBuilder:
        """Add headers"""
        
    @abstractmethod
    def body(self, body:str) -> RequestBuilder:
        """Add a body"""
        
    @abstractmethod
    def build(self) -> RequestBuilder:
        """Build the request"""
    
    @abstractmethod
    def reset(self) -> RequestBuilder:
        """Reset the builder"""
    

class HttpRequestBuilder(RequestBuilder):
    def __init__(self) -> None:
        self._method: str = ""
        self._path: str = ""
        self._params: dict[str, str] = {}
        self._header: dict[str, str] = {}
        self._body: str = ""
    
    def method(self, method:str) -> RequestBuilder:
        self._method = method.upper()
        return self
    
    def path(self, path:str) -> RequestBuilder:        
        self._path = path
        return self
    
    def query_param(self, key:str, value:str) -> RequestBuilder:
        if key == "":
            raise ValueError
            
        self._params[key] = value
        return self
    
    def header(self, key:str, value:str) ->RequestBuilder:
        if key =="":
            raise ValueError
        
        self._header[key] = value
        return self
    
    def body(self, body:str) -> RequestBuilder:
        self._body = body
        return self
    
    def reset(self) -> RequestBuilder:
        self._method: str = ""
        self._path: str = ""
        self._params: dict[str, str] = {}
        self._header: dict[str, str] = {}
        self._body: str = ""
        return self
        
    def build(self) -> HttpRequest:
        if self._method == "":
            raise ValueError
        
        if not self._path.startswith('/'):
            raise ValueError
        
        if self._method == "GET" and self._body != "":
            raise ValueError

        return HttpRequest(self._method, self._path, dict(self._params), dict(self._header), self._body)
    

class ApiRequestDirector:
    def make_json_get(self, builder:RequestBuilder, path:str) -> HttpRequest:
        builder.reset()
        builder.method("GET")
        builder.path(path)
        builder.header("Accept", "application/json")
        return builder.build()
        
    def make_json_post(self, builder:RequestBuilder, path:str, json_body:str) -> HttpRequest:
        builder.reset()
        builder.method("POST")
        builder.path(path)
        builder.header("Accept", "application/json")
        builder.header("Content-Type", "application/json")
        builder.body(json_body)
        return builder.build()
    
        
def run_example():     
    director = ApiRequestDirector(HttpRequestBuilder())
    request = director.make_json_get()
    print(request)
    request = director.make_json_post()
    print(request)
    
    
    