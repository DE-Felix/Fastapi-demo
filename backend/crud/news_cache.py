from fastapi.encoders import jsonable_encoder
from sqlalchemy import func, select, update

from sqlalchemy.ext.asyncio import AsyncSession

from models.news import Category, News
from cache.news_cache import get_cached_categories, set_cache_categories


async def get_categories(db: AsyncSession, skip: int = 0, limit: int = 100):

    cached_categories = await get_cached_categories()
    if cached_categories:
        return cached_categories
    stmt = select(Category).order_by(Category.sort_order).offset(skip).limit(limit)
    result = await db.execute(stmt)
    categories = result.scalars().all()

    if categories:
        categories = jsonable_encoder(categories)
        await set_cache_categories(categories)

    return categories

async def get_news_list(
        db:AsyncSession,
        category_id : int,
        skip : int = 0,
        limit:int = 10
):
    # 查询的是指定分类下的所有新闻
    stmt = (select(News)
            .where(News.category_id == category_id)
            .order_by(News.publish_time.desc(), News.id.desc())
            .offset(skip).limit(limit))
    result = await db.execute(stmt)
    return result.scalars().all()

async def get_news_count(
        db:AsyncSession,
        category_id : int
):
    stmt = select(func.count(News.id)).where(News.category_id == category_id)
    result = await db.execute(stmt)
    return result.scalar_one()  # 只能有一个结果，否则报错


async def get_news_detail(
        db: AsyncSession,
        news_id: int
):
    # 获取新闻详情
    stmt = select(News).where(News.id == news_id)
    result = await db.execute(stmt)

    return result.scalar_one_or_none()

async def increase_new_views(db: AsyncSession, news_id: int):
    stmt = update(News).where(News.id == news_id).values(views=News.views + 1)
    result = await db.execute(stmt)
    await db.commit()

    return result.rowcount > 0

async def get_related_news(db: AsyncSession, news_id: int, category_id: int, limit: int = 5):

    stmt = (
        select(News)
        .where(
            News.id != news_id,
            News.category_id == category_id
        )
        .order_by(
            News.views.desc(),
            News.publish_time.desc()
        )
        .limit(limit)
    )

    result = await db.execute(stmt)
    related_news = result.scalars().all()
    return [
        {
            "id": item.id,
            "title": item.title,
            "content": item.content,
            "image": item.image,
            "author": item.author,
            "publishTime": item.publish_time,
            "categoryId": item.category_id,
            "views": item.views
        }
        for item in related_news
    ]



