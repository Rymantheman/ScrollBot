import discord
import logging
import os
from discord.ext import commands
import json
from discord.ui import View, Button

import typing

intents = discord.Intents.all()
intents.typing = False
intents.presences = False
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix="!", intents=intents)

class QuizView(discord.ui.View):
    def __init__(self, question, correct_answer):
        super().__init__(timeout=60)
        self.correct_answer = correct_answer



    
    async def on_timeout(self) -> None:
        for button in self.children:
            button.disabled = True

        if self.message:
            await self.message.edit(view=self)


    

try:
    with open("actives_list.json", encoding='utf-8') as AL:
        active_list = json.load(AL)
except FileNotFoundError:
    active_list = {}

def get_brother_from_id(itr: discord.Interaction, member_id: str):
    '''Get a brother's name from his Discord ID'''
    member = itr.guild.get_member(int(member_id))
    return member

@bot.tree.command()
async def list_commands(itr: discord.Interaction):
    # TODO: Implement help message explaining all commands
    await itr.response.send_message("Not yet implemented.")

@bot.event
async def on_ready():
    await bot.tree.sync()
    print(f"Logged in as {bot.user}")

def save_activelist():
    '''Dumps active list to json file'''
    with open("actives_list.json", "w", encoding="utf-8") as AL:
        json.dump(active_list, AL, indent=4)

@bot.tree.command()
async def register_brother(itr: discord.Interaction, brother: discord.Member, scroll_num: int, *, pledge_class: str):
    '''Adds brother's Discord ID, scroll number, pledge class, and temp_scroll to active list'''
    a = str(brother.id)
    b = int(scroll_num)
    c = str(pledge_class)

    active_list[a] = {"scroll_number": b, "pledge_class": c, "temp_scroll": ""} # init temp_scroll as empty string
    save_activelist()
    await itr.response.send_message(f"{brother.mention} #{scroll_num}, member of {pledge_class} class has been registered!")

# ----- SCROLL COMMANDS ----- #
def is_higher_scroll(active1: discord.Member, active2: discord.Member):
    '''Check if brother is higher scroll than another'''
    if isinstance(active2, discord.Member):
        if int(active_list[str(active1.id)]["scroll_number"]) < int(active_list[str(active2.id)]["scroll_number"]):
            return True
        else:
            return False
    # If active2 is a string, then search through IDs, match, then compare scroll numbers
    elif isinstance(active2, str):
        if int(active_list[str(active1.id)]["scroll_number"]) < int(active_list[str(active2)]["scroll_number"]):
            return True
        else:
            return False

def is_same_pledge_class(active1: discord.Member, active2: discord.Member):
    '''Check if two brothers in same pledge class'''
    if active_list[str(active1.id)]["pledge_class"] == active_list[str(active2.id)]["pledge_class"]:
        return True
    else:
        return False

def has_tempscroll(active: discord.Member):
    if isinstance(active, discord.Member):
        return (active_list[str(active.id)]["temp_scroll"] != "")

@bot.tree.command()
async def scroll(itr: discord.Interaction, brother: discord.Member, *, scroll_message: str):
    '''Allow a brother to scroll another brother'''

    # Make sure author is registered
    if str(itr.user.id) not in active_list:
        await itr.response.send_message("You aren't registered. To register, use command:\n\n/register_brother [@brother] [scroll number] [pledge class].")
        return
    
    # Check if brother being scrolled is registered
    if str(brother.id) in active_list:
        # Higher scroll, different pledge class
        if is_higher_scroll(itr.user, brother) and not is_same_pledge_class(itr.user, brother):
            await itr.response.send_message(f"{itr.user.mention} has scrolled {brother.mention}!\n{scroll_message}")

        # Higher scroll, same pledge class
        elif is_higher_scroll(itr.user, brother) and is_same_pledge_class(itr.user, brother):
            await itr.response.send_message(f"You cannot scroll your pledge brother {brother.mention}!")

        # Lower scroll
        elif not is_higher_scroll(itr.user, brother):
            # Check if has a temp scroll that is higher
            if has_tempscroll(itr.user):
                if is_higher_scroll(get_brother_from_id(itr, active_list[str(itr.user.id)]["temp_scroll"]), brother) and not is_same_pledge_class(get_brother_from_id(itr, active_list[str(itr.user.id)]['temp_scroll']), brother):
                    await itr.response.send_message(f"{itr.user.mention} has used his given scroll from {get_brother_from_id(itr, active_list[str(itr.user.id)]['temp_scroll']).mention} to scroll "
                            + f"{brother.mention}!\n{scroll_message}")
                    active_list[str(itr.user.id)]["temp_scroll"] = ""
                    save_activelist()
            # Lower scroll, no tempscroll
            else:
                # Lower scroll and same pledge class
                if is_same_pledge_class(itr.user, brother):
                    await itr.response.send_message(f"You cannot scroll your pledge brother {brother.mention} and you are a lower scroll!")
                # Lower scroll, different pledge class
                else:
                    await itr.response.send_message(f"You cannot scroll {brother.mention} as you are a lower scroll!")    
    else:
        await itr.response.send_message(f"{brother.mention} is not registered. To register, use command:\n\n/register_brother [@brother] [scroll number] [pledge class].")

async def warn_not_registered(itr, brother):
    await itr.response.send_message(f"{brother.mention} is not registered. To register, use command:\n\n/register_brother [@brother] [scroll number] [pledge class].")

@bot.tree.command()
async def give_scroll(itr: discord.Interaction, brother: discord.Member):
    # Verify that giver and receiver are registered
    if str(itr.user.id) not in active_list:
        await warn_not_registered(itr, itr.user)
        return
    if str(brother.id) not in active_list:
        await warn_not_registered(itr, brother)
        return
    
    active_list[str(brother.id)]["temp_scroll"] = str(itr.user.id)
    save_activelist()
    await itr.response.send_message(f"{itr.user.mention} has given their scroll to {brother.mention}!")


# ----- END SCROLL COMMANDS ----- #


# ----- Calendar / Events ----- #
@bot.tree.command()
async def upcoming(itr: discord.Interaction):
    '''List all upcoming events'''
    await itr.response.send_message("Not implemented yet.")

@bot.tree.command()
async def set_reminder(itr: discord.Interaction, whom: discord.Role, t: str, message: str):
    '''Ping a reminder (message) to a role in t amount of time'''
    await itr.response.send_message("Not implemented yet.")

@bot.tree.command()
async def endstatement(itr: discord.Interaction):
    '''Clarifies TKEs End Statement'''
    await itr.response.send_message("Better Men For A Better World!")

# TODO: Correctly format active list
@bot.tree.command()
async def list_actives(itr: discord.Interaction):
    await itr.response.send_message(json.dumps(active_list, indent=2))

# Handle Logging
handler = logging.FileHandler(filename='bot-log.txt', encoding='utf-8', mode='w')

# Get token from txt file
with open('token.txt') as token_file:
    token = token_file.readline().strip()

bot.run(token, log_handler=handler, log_level=logging.DEBUG)

                                                            
#   @%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%  
#    %%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%%   
#     %%%%************************************************************************************%%%%    
#       %%%****#@@@@@@@@@@@@@@@@@@@@@@@@@@*@@@@@@*********@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@@****@%%%     
#        %%%*****@.                      @*@#   @********@    @@*@                    .@****%%%%      
#         %%%*****@                      @*@#   @*******@    @@**@                    @****%%%@       
#          %%%#****@.   @@@@@@-   @@@@@@@@*@#   @******@.   %@***@    @@@@@@@@@@#    @****%%%%        
#           %%%%****@.   @@**@-   @********@#   @*****@.   #@****@    @*******@-   .@****%%%+         
#            %%%%****@@@@@@@*@-   @********@#   @****@.   *@*****@    @@@@@**@@@@@@@****%%%           
#             @%%%***********@-   @********@#   @***@.   -@******@       +@************%%%            
#              %%%%**********@-   @********@#   @**@.   .@*******@       +@***********%%%             
#               =%%%*********@-   @********@#   @*@:   .@********@    @@@@@*********%%%%              
#                 %%%********@-   @********@#   @@-   .@*********@    @**@@@@@@@***@%%%               
#                  %%%*******@-   @********@#        .@**********@    @*@    @%***%%%%                
#                   %%%******@-   @********@#        @***********@    @@    @#***%%%@                 
#                    %%%#****@-   @********@#   @@    @**********@    @.  .@****%%%%                  
#                     %%%%***@@   @********@#   @%@   .@*********@   .    @****%%%+                   
#                      %%%%***@@  @********@#   @*%@   .@********@       @****%%%                     
#                       @%%%***%@ @********@#   @**%@    @*******@     .@****%%%                      
#                        %%%%***#@@********@#   @***%@   .@******@    .@****%%%                       
#                          %%%****@********@#   @****%@    @**************%%%%                        
#                           %%%************@#   @*****%@    @************@%%%                         
#                            %%%***********@#   @******%@    @**********%%%%                          
#                             %%%**********@#   @*******%@.  .@********%%%@                           
#                              %%%#********@#   @********%@    @******%%%%                            
#                               %%%%*******@#   @*********%@   .@****%%%*                             
#                                %%%%******@#   @**********%@..@#***%%%                               
#                                 @%%%*****@#   @***********%@@****%%%                                
#                                  %%%%****@#   @************%****%%%                                 
#                                    %%%****@*  @***************%%%%                                  
#                                     %%%****@@ @**************@%%%                                   
#                                      %%%****@@@*************%%%%                                    
#                                       %%%****@@************%%%@                                     
#                                        %%%%***%***********%%%%                                      
#                                         %%%%*************%%%+                                       
#                                          %%%%***********%%%                                         
#                                           @%%%*********%%%                                          
#                                            %%%%*******%%%                                           
#                                              %%%****%%%%                                            
#                                               %%%**%%%%                                             
#                                                %%%%%%%                                              
#                                                 %%%%@                                               
#                                                  %%%                                                
#                                                   -                                                 
                                                                                                    

