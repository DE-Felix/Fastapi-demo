from fastapi.encoders import jsonable_encoder
from fastapi.responses import JSONResponse




def success_response(message:str="success", data=None):

    content = {"message": message,
               "data": data,
               "code": 200,
               }

    return JSONResponse( content=jsonable_encoder(content))
