from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud import news  # crud 模块；调用必须带 news. 前缀
from schemas.news import CategoryListResponse

router = APIRouter(prefix="/api/news", tags=["news"])

# 命名约定：crud 层用 get_*（查数据），router 层用 read_*（HTTP 接口）
# 两层不重名，写漏 news. 前缀时会直接 NameError，而不是静默递归调用自己


def serialize_news(news_item) -> dict:
    """列表接口统一输出驼峰字段，前端只认 publishTime。"""
    return {
        "id": news_item.id,
        "title": news_item.title,
        "description": news_item.description,
        "image": news_item.image,
        "author": news_item.author,
        "publishTime": news_item.publish_time,
        "categoryId": news_item.category_id,
        "views": news_item.views,
    }


@router.get("/categories", response_model=CategoryListResponse)
async def read_categories(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),  # 注意：传函数本身，不要加括号调用
):
    categories = await news.get_categories(db, skip, limit)
    return CategoryListResponse(data=categories)

@router.get("/list")
async def read_news_list(
     category_id: int = Query(..., alias="categoryId"),
     page: int = Query(1, alias="page", ge=1),
     page_size: int = Query(10, alias="pageSize", le=100),
     db: AsyncSession = Depends(get_db),
):
    offset = (page - 1) * page_size
    news_list = await news.get_news_list(db, category_id, offset, page_size)
    total = await news.get_news_count(db, category_id)
    has_more = (offset + len(news_list)) < total

    return {
        "code": 200,
        "message": "获取新闻列表成功",
        "data":{
            "list": [serialize_news(item) for item in news_list],
            "total": total,
            "hasMore":has_more
      }
    }


@router.get("/detail")
async def read_news_detail(
        news_id: int = Query(..., alias="id"),
        db: AsyncSession = Depends(get_db)
):
    news_detail = await news.get_news_detail(db, news_id)
    if news_detail is None:
        raise HTTPException(status_code=404, detail="新闻不存在")
    views_res =await news.increase_new_views(db, news_detail.id)
    if not views_res:
         raise HTTPException(status_code=404, detail="更新浏览量失败")

    related_news = await news.get_related_news(
        db,
        news_detail.id,
        news_detail.category_id
    )

    return {
        "code": 200,
        "message":"success",
        "data":{
            "id":news_detail.id,
            "title":news_detail.title,
            "content":news_detail.content,
            "image":news_detail.image,
            "author":news_detail.author,
            "publishTime":news_detail.publish_time,
            "categoryId":news_detail.category_id,
            "views":news_detail.views,
            "relatedNews": related_news

        }
     }
