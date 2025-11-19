import os
import random
import requests
import discord
from discord.ext import commands

# ---------------- CONFIG ----------------
API_KEY = "28a3793ee05048cb83069d15a0a7a648dc0e297651dfa3bca62d211fbb0b2215cde7754e4a9bdc75c1d80b687e457bd49697a2a28982f54e49ad546d767d1079"
USER_ID = 5601063  # integer
DISCORD_TOKEN = "MTQ0MDc0MDkyNjA1NzIyMjI3Ng.G3fgI6.ftMGviSGRHgO26gnle66pPYhNy3IFvzI9Cmh6w"

RESULTS_PER_PAGE = 100  # more results fetched = more variety
MEDIA_SAVE_FOLDER = "downloaded_media"
os.makedirs(MEDIA_SAVE_FOLDER, exist_ok=True)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)

# ---------------- HELPERS ----------------
def search_rule34(tags, limit=RESULTS_PER_PAGE, pid=0):
    url = "https://api.rule34.xxx/index.php"
    params = {
        "page": "dapi",
        "s": "post",
        "q": "index",
        "tags": tags,
        "json": 1,
        "api_key": API_KEY,
        "user_id": USER_ID,
        "limit": limit,
        "pid": pid
    }
    try:
        r = requests.get(url, params=params, timeout=10)
        r.raise_for_status()
        return r.json()
    except:
        return []

def save_media(url, post_id):
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        ext = url.split(".")[-1]
        path = os.path.join(MEDIA_SAVE_FOLDER, f"{post_id}.{ext}")
        with open(path, "wb") as f:
            f.write(response.content)
        return path
    except:
        return None

# ---------------- COMMAND ----------------
@bot.command(name="r34")
async def r34(ctx, *args):
    """
    Usage examples:
    !r34 catgirl yuri            -> random result
    !r34 catgirl yuri 5          -> 5 results
    !r34 catgirl yuri explicit   -> explicit rating
    !r34 catgirl yuri 5 explicit -> 5 results + explicit rating
    """

    if len(args) == 0:
        await ctx.send("Usage: !r34 <tags> [count] [rating]")
        return

    # Detect rating (if last argument is a known rating)
    possible_rating = args[-1].lower()
    ratings = ["safe", "questionable", "explicit", "all"]

    if possible_rating in ratings:
        rating = possible_rating
        args = args[:-1]  # remove rating from list
    else:
        rating = "all"

    # Detect count if last argument is a number
    count = 1
    if len(args) > 0 and args[-1].isdigit():
        count = max(1, min(int(args[-1]), 20))  # limit 1-20 for spam protection
        args = args[:-1]

    # Remaining arguments are tags
    tags = " ".join(args)

    # Fetch posts
    posts = search_rule34(tags)
    if not posts:
        await ctx.send("No results found.")
        return

    # Filter by rating if needed
    if rating != "all":
        posts = [p for p in posts if p["rating"] == rating]
        if not posts:
            await ctx.send(f"No results with rating `{rating}`.")
            return

    # Randomly pick N posts
    chosen = random.sample(posts, k=min(count, len(posts)))

    # Send them
    for post in chosen:
        url = post.get("file_url")
        if not url:
            continue

        msg = f"**ID:** {post['id']}\n**Tags:** {post['tags']}\n**Rating:** {post['rating']}\n{url}"
        await ctx.send(msg)

@bot.command(name="save")
async def save(ctx, post_id: int, url: str):
    """Save media to local folder"""
    path = save_media(url, post_id)
    if path:
        await ctx.send(f"Saved as `{path}`")
    else:
        await ctx.send("Save failed.")

# ---------------- RUN BOT ----------------
bot.run(DISCORD_TOKEN)
