import discord
import logging
import os
from discord.ext import commands
from operator import contains
import json

# LIST OF INTENTS TODO: Move to separate file
intents = discord.Intents.default()
intents.typing = False
intents.presences = False
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

try:
    with open("actives_list.json", encoding='utf-8') as AL:
        active_list = json.load(AL)
except FileNotFoundError:
    active_list = {}

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def register_brother(ctx, member: discord.Member, scroll_num, *, pledge_class):
    '''Adds brother's Discord ID, scroll number, and pledge class to active list'''
    a = str(member.id)
    b = int(scroll_num)
    c = str(pledge_class)

    active_list[a] = {"scroll_number": b, "pledge_class": c}
    save_actives()
    await ctx.send(f"{member.mention} #{scroll_num}, member of {pledge_class} class has been registered")

# ----- SCROLL COMMANDS ----- #

def is_lower_scroll(active1: discord.Member, active2: discord.Member):
    '''Check if brother is lower scroll than another'''
    if int(active_list[str(active1.id)]["scroll_number"]) < int(active_list[str(active2.id)]["scroll_number"]):
        return True
    else:
        return False

def is_same_pledge_class(active1: discord.Member, active2: discord.Member):
    '''Check if two brothers in same pledge class'''
    if active_list[str(active1.id)]["pledge_class"] == active_list[str(active2.id)]["pledge_class"]:
        return True
    else:
        return False

@bot.command()
async def scroll(ctx, member: discord.Member, *, scroll_message):
    '''Allow a brother to scroll another brother'''
    if is_lower_scroll(ctx.author, member):
        if is_same_pledge_class(ctx.author, member):
            # Higher scroll, same pledge class
            await ctx.send(f"You cannot scroll your pledge brother {member.mention}!")
        # Higher scroll, different pledge class
        else:
            await ctx.send(f'{ctx.author.mention} has scrolled {member.mention}\n{str(scroll_message)}!')
    # Same pledge class, lower scroll anyway
    elif is_same_pledge_class(ctx.author, member): 
        await ctx.send(f"You cannot scroll your pledge brother {member.mention} and you are a lower scroll!")
    # Lower scroll, different pledge class
    else:
        await ctx.send(f"You cannot scroll {member.mention}!")

@bot.command()
async def give_scroll(ctx, member: discord.Member):
    # TODO: Make give_scroll command
    pass
# ----- END SCROLL COMMANDS ----- #

@bot.command()
async def upcoming(ctx):
    '''List all upcoming events'''
    pass

@bot.command()
async def set_reminder(ctx, whom, t, message):
    '''Ping a reminder (message) to a role in t amount of time'''
    pass

@bot.command()
async def endstatement(ctx):
    '''Clarifies TKEs End Statement'''
    await ctx.send("Better Men For A Better World!")

def save_actives():
    '''Dumps active list to json file'''
    with open("actives_list.json", "w", encoding="utf-8") as AL:
        json.dump(active_list, AL, indent=4)


# TODO: Correctly format active list
@bot.command()
async def list_actives(ctx):
    await ctx.send(active_list)

# Handle Logging
handler = logging.FileHandler(filename='bot-log.txt', encoding='utf-8', mode='w')

# Get token from txt file
with open('token.txt') as token_file:
    token = token_file.readline().strip()

bot.run(token, log_handler=handler, log_level=logging.DEBUG)


#                                      /\
#                                     /  \
#                                    /    \
#                                   /      \
#                                  /        \
#                                 /          \
#                                /            \
#                               /              \ 
#                              /                \
#                             /                  \ 
#                            /                    \ 
#                           /                      \
#                          /                        \
#                         /__________________________\