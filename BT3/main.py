import time
from auth import create_access_token, get_current_user, require_admin
import database
from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.middleware.cors import CORSMiddleware
from models import (
    LoginRequest,
    ResourceCreate,
    ResourcePublishUpdate,
    ResourceResponse,
    TokenResponse,
    UserResponse,
)
app = FastAPI(title="Resource Management API")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
request_counter = 0
@app.middleware("http")
async def log_and_track_requests(request: Request, call_next):
    global request_counter
    request_counter += 1

    request_id = f"req-{int(time.time() * 1000)}-{request_counter}"
    start_time = time.time()

    response = await call_next(request)

    process_time = time.time() - start_time
    process_time_str = f"{process_time:.4f}s"

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = process_time_str

    print(
        f"[LOG] Request ID: {request_id} | "
        f"Method: {request.method} | "
        f"Path: {request.url.path} | "
        f"Status: {response.status_code} | "
        f"Time: {process_time_str}"
    )

    return response
@app.get("/health")
def health_check():
    return {"status": "ok"}
@app.post("/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest):
    user = database.get_user_by_username(payload.username)

    if not user or user["password"] != payload.password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Tên đăng nhập hoặc mật khẩu không chính xác",
        )
    if not user["is_active"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Tài khoản đã bị khóa",
        )
    token_payload = {"sub": user["username"], "role": user["role"]}
    token = create_access_token(data=token_payload)
    return {"access_token": token, "token_type": "bearer"}
@app.get("/users/me", response_model=UserResponse)
def get_me(current_user: dict = Depends(get_current_user)):
    return current_user
@app.get("/resources", response_model=list[ResourceResponse])
def list_resources(current_user: dict = Depends(get_current_user)):
    all_resources = database.get_all_resources()

    if current_user["role"] == "admin":
        return all_resources
    result = []
    for res in all_resources:
        if res["is_published"]:
            result.append(res)
    return result
@app.get("/resources/{resource_id}", response_model=ResourceResponse)
def get_resource_detail(
    resource_id: int, current_user: dict = Depends(get_current_user)
):
    resource = database.get_resource_by_id(resource_id)
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )
    if current_user["role"] != "admin" and not resource["is_published"]:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )

    return resource
@app.post(
    "/resources",
    response_model=ResourceResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_resource_endpoint(
    payload: ResourceCreate, current_user: dict = Depends(require_admin)
):
    new_resource = database.create_resource(
        title=payload.title,
        description=payload.description,
        url=payload.url,
        is_published=payload.is_published,
        created_by=current_user["username"],
    )
    return new_resource
@app.patch("/resources/{resource_id}/publish", response_model=ResourceResponse)
def publish_resource_endpoint(
    resource_id: int,
    payload: ResourcePublishUpdate,
    current_user: dict = Depends(require_admin),
):
    resource = database.get_resource_by_id(resource_id)
    if not resource:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )
    updated_resource = database.update_resource_publish(
        resource_id, payload.is_published
    )
    return updated_resource
@app.delete("/resources/{resource_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_resource_endpoint(
    resource_id: int, current_user: dict = Depends(require_admin)
):
    success = database.delete_resource_by_id(resource_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Tài nguyên không tồn tại",
        )
    return None