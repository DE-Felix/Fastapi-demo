from pydantic import BaseModel, ConfigDict


class CategoryOut(BaseModel):
    """新闻分类返回结构"""

    # 允许直接从 SQLAlchemy 的 ORM 对象读取属性
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    sort_order: int


class CategoryListResponse(BaseModel):
    code: int = 200
    message: str = "获取新闻分类成功"
    data: list[CategoryOut]
