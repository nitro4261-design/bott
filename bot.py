import discord
from discord.ext import commands
import requests
from bs4 import BeautifulSoup
import re
import time
from concurrent.futures import ThreadPoolExecutor

intents = discord.Intents.default()
intents.typing = False
intents.presences = False

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected to Discord!')

def rate_limiter(rate, period=3600):  
    def decorator(func):
        def wrapper(*args, **kwargs):
            start_time = time.time()
            count = 0
            while True:
                if time.time() - start_time > period:
                    start_time = time.time()
                    count = 0
                if count < rate:
                    count += 1
                    return func(*args, **kwargs)
                else:
                    time.sleep(1)
        return wrapper
    return decorator

@rate_limiter(1000)
def scrape_ip(url):
    try:
        response = requests.get(url)
        soup = BeautifulSoup(response.content, 'html.parser')
        ip_address = re.findall(r'\b\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}\b', soup.get_text())
        with open("ips.txt", "a") as f:
            for ip in ip_address:
                f.write("%s\n" % ip)
    except Exception as e:
        print(f"An error occurred: {e}")

@bot.command(name='rate')
async def scrape_ips_rate(ctx, rate: int):
    try:
        urls = ["http://example.com", "http://example.net"]
        with ThreadPoolExecutor(max_workers=10) as executor:
            futures = [executor.submit(scrape_ip, url) for url in urls]
            for future in futures:
                future.result()
        await ctx.send(file=discord.File("ips.txt"))
    except Exception as e:
        await ctx.send(f"An error occurred: {e}")

bot.run('YOUR_TOKEN')
