import os, asyncio, discord
from discord.ext import commands
from getpass import getpass

intents = discord.Intents.default()
intents.members = True
bot = commands.Bot(command_prefix='!', intents=intents)
GUILD = int(input('Discord server ID: '))
TOKEN = os.getenv('DISCORD_TOKEN') or getpass('Bot token (hidden): ')
ROLES = [('Founder',0xa71919),('Co-Founder',0xd43c3c),('Lead Developer',0xe77d24),('Developer',0xe7b44a),('Community Manager',0xa855f7),('Administrator',0xec4899),('Moderator',0x3b82f6),('Trial Moderator',0x60a5fa),('Content Creator',0xd946ef),('Beta Tester',0x22c55e),('Early Supporter',0xd4af37),('Server Booster',0xf47fff),('Monster Main',0x991b1b),('Civilian Main',0x14b8a6),('Survivor',0x9ca3af)]
GROUPS = {
'01 — INFORMATION': 'welcome rules announcements game-information frequently-asked-questions social-links bot-setup',
'02 — DEVELOPMENT': 'development-updates sneak-peeks patch-notes development-roadmap developer-logs community-polls',
'03 — COMMUNITY': 'general introductions game-discussion media clips-and-screenshots fan-art off-topic bot-commands',
'04 — MATCHMAKING': 'looking-for-players private-lobbies community-events',
'05 — SUPPORT': 'bug-reports game-suggestions player-reports create-a-ticket',
'06 — EARLY ACCESS': 'beta-announcements beta-discussion beta-bug-reports beta-feedback',
'08 — STAFF ONLY': 'staff-chat moderation-logs staff-announcements staff-reports join-leave-logs',
'09 — DEVELOPMENT TEAM': 'developer-chat development-tasks map-development character-development scripting internal-testing unreleased-content'}
STAFF=['Founder','Co-Founder','Community Manager','Administrator','Moderator','Trial Moderator']
DEV=['Founder','Co-Founder','Lead Developer','Developer']
READONLY=set('welcome rules announcements game-information frequently-asked-questions social-links bot-setup development-updates sneak-peeks patch-notes development-roadmap developer-logs beta-announcements create-a-ticket'.split())
MESSAGES={'welcome':'Welcome to Camp! Survive the night. Follow development, find teammates and help test our unofficial Roblox survival horror fan project.','rules':'1. Respect everyone.\n2. No harassment, slurs, spam or scams.\n3. No explicit content or personal information.\n4. No cheating or exploit distribution.\n5. Use the correct channels.\n6. Follow Discord and Roblox rules.\n7. Report issues privately using tickets.','game-information':'An unofficial Roblox survival horror fan project featuring one Monster and seven Civilians. Release dates and features will be announced here.','frequently-asked-questions':'Release date: TBA.\nBeta access: watch announcements.\nBug reports: use the support channels.','bot-setup':'Optional integrations (server owner must authorize each):\nCarl-bot: https://carl.gg/\nDyno: https://dyno.gg/\nSesh: https://sesh.fyi/\nStatbot: https://statbot.net/\nTicket Tool (optional alternative): https://tickettool.xyz/','create-a-ticket':'Use /ticket to open a private support channel. Use /close inside it when finished.'}

def allowed(member):
    return member.guild_permissions.manage_messages or any(r.name in STAFF for r in member.roles)

@bot.tree.command(name='ticket',description='Open a private support ticket')
async def ticket(i:discord.Interaction):
    if not i.guild or i.guild.id != GUILD: return await i.response.send_message('Unavailable here.',ephemeral=True)
    if not any(r.name in ['Survivor','Beta Tester']+STAFF+DEV for r in i.user.roles) and not i.user.guild_permissions.administrator: return await i.response.send_message('Accept the rules first.',ephemeral=True)
    await i.response.defer(ephemeral=True)
    g=i.guild
    existing=discord.utils.get(g.text_channels,name=f'ticket-{i.user.id}')
    if existing: return await i.followup.send(f'Your ticket: {existing.mention}',ephemeral=True)
    perms={g.default_role:discord.PermissionOverwrite(view_channel=False),i.user:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True),g.me:discord.PermissionOverwrite(view_channel=True,send_messages=True,manage_channels=True)}
    for r in g.roles:
        if r.name in STAFF: perms[r]=discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True)
    c=await g.create_text_channel(f'ticket-{i.user.id}',overwrites=perms,topic=f'Support ticket for {i.user.id}')
    await c.send(f'{i.user.mention}, describe your issue here. Staff will respond when available.')
    await i.followup.send(f'Created {c.mention}',ephemeral=True)

@bot.tree.command(name='close',description='Close your support ticket')
async def close(i:discord.Interaction):
    if not i.guild or i.guild.id!=GUILD or not i.channel.name.startswith('ticket-') or not (i.channel.name==f'ticket-{i.user.id}' or allowed(i.user)): return await i.response.send_message('Not permitted.',ephemeral=True)
    await i.response.send_message('Closing ticket.',ephemeral=True)
    await i.channel.delete(reason='Ticket closed by authorized user')

@bot.tree.command(name='purge',description='Remove recent messages (moderators only)')
@discord.app_commands.default_permissions(manage_messages=True)
async def purge(i:discord.Interaction,amount:discord.app_commands.Range[int,1,100]):
    if not i.guild or i.guild.id!=GUILD or not i.user.guild_permissions.manage_messages: return await i.response.send_message('Not permitted.',ephemeral=True)
    await i.response.defer(ephemeral=True)
    deleted=await i.channel.purge(limit=amount)
    await i.followup.send(f'Removed {len(deleted)} messages.',ephemeral=True)

SENIOR=['Founder','Co-Founder','Community Manager','Administrator']
PUBLISH=SENIOR+['Lead Developer','Developer']

def access(g, roles, readers, writers, voice=False):
    result={g.default_role:discord.PermissionOverwrite(view_channel=False,send_messages=False,connect=False),g.me:discord.PermissionOverwrite(view_channel=True,send_messages=True,read_message_history=True,manage_channels=True,connect=True)}
    for name in set(readers+writers):
        target=g.default_role if name=='everyone' else roles[name]
        write=name in writers
        result[target]=discord.PermissionOverwrite(view_channel=True,read_message_history=True,send_messages=write,send_messages_in_threads=write,create_public_threads=write,create_private_threads=write,add_reactions=write,use_application_commands=write,connect=voice,speak=voice)
    return result

class Verify(discord.ui.View):
    def __init__(self): super().__init__(timeout=None)
    @discord.ui.button(label='Accept rules and enter camp',style=discord.ButtonStyle.success,custom_id='camp:verify:v2')
    async def verify(self,i,button):
        if not i.guild or i.guild.id!=GUILD: return await i.response.send_message('Unavailable.',ephemeral=True)
        role=discord.utils.get(i.guild.roles,name='Survivor')
        if not role: return await i.response.send_message('Contact staff.',ephemeral=True)
        try: await i.user.add_roles(role,reason='Accepted community rules')
        except discord.Forbidden: return await i.response.send_message('Contact staff: bot role must be above Survivor.',ephemeral=True)
        await i.response.send_message('Welcome to camp! Community channels are now unlocked.',ephemeral=True)

@bot.event
async def on_member_join(member):
    if member.guild.id!=GUILD or member.bot: return
    c=discord.utils.get(member.guild.text_channels,name='welcome')
    r=discord.utils.get(member.guild.text_channels,name='rules')
    if c and r: await c.send(f'Welcome {member.mention}! Read {r.mention} and accept the rules to unlock the community.',allowed_mentions=discord.AllowedMentions(users=True,roles=False,everyone=False))
    log=discord.utils.get(member.guild.text_channels,name='join-leave-logs')
    if log: await log.send(f'Joined: {member} ({member.id})',allowed_mentions=discord.AllowedMentions.none())

@bot.event
async def on_member_remove(member):
    if member.guild.id!=GUILD: return
    log=discord.utils.get(member.guild.text_channels,name='join-leave-logs')
    if log: await log.send(f'Left: {member} ({member.id})',allowed_mentions=discord.AllowedMentions.none())

ran=False
@bot.event
async def on_ready():
    global ran
    if ran:return
    ran=True
    g=bot.get_guild(GUILD)
    if not g: print('Bot is not in that server.'); await bot.close(); return
    try:
        roles={}
        for name,color in reversed(ROLES):
            roles[name]=discord.utils.get(g.roles,name=name) or await g.create_role(name=name,colour=discord.Colour(color),mentionable=False)
        for name in STAFF:
            r=roles[name]
            if name in ['Moderator','Administrator','Community Manager']:
                p=r.permissions; p.update(manage_messages=True,moderate_members=True); await r.edit(permissions=p)
        bot.add_view(Verify())
        verified=['Survivor']+STAFF+DEV+['Beta Tester']
        for name,channels in GROUPS.items():
            readers=STAFF if 'STAFF ONLY' in name else DEV if 'DEVELOPMENT TEAM' in name else ['Beta Tester']+STAFF+DEV if 'EARLY ACCESS' in name else verified
            perms=access(g,roles,readers,readers)
            cat=discord.utils.get(g.categories,name=name) or await g.create_category(name,overwrites=perms)
            await cat.edit(overwrites=perms)
            for ch in channels.split():
                rr=list(readers); ww=list(readers)
                if ch in ['welcome','rules']: rr=['everyone']+STAFF+DEV; ww=SENIOR
                elif ch=='bot-setup': rr=SENIOR; ww=SENIOR
                elif ch=='player-reports': rr=STAFF; ww=STAFF
                elif ch in ['moderation-logs','join-leave-logs','staff-announcements']: ww=SENIOR
                elif ch=='beta-announcements': ww=PUBLISH; rr=list(set(rr+ww))
                elif ch in READONLY or ch=='community-polls': ww=PUBLISH
                cp=access(g,roles,rr,ww)
                if ch=='create-a-ticket':
                    for rn in rr: cp[roles[rn]].use_application_commands=True
                c=discord.utils.get(cat.text_channels,name=ch)
                if not c:
                    c=await g.create_text_channel(ch,category=cat,overwrites=cp,topic=ch.replace('-',' ').capitalize())
                    if ch in MESSAGES: await c.send(embed=discord.Embed(title=ch.replace('-',' ').title(),description=MESSAGES[ch],colour=0xa71919))
                else: await c.edit(overwrites=cp)
                if ch=='rules':
                    found=False
                    async for msg in c.history(limit=100):
                        if msg.author.id==bot.user.id and msg.content.startswith('**Verification**'):
                            await msg.edit(view=Verify()); found=True; break
                    if not found: await c.send('**Verification** — Read the rules above, then click below to unlock the community.',view=Verify())
                if ch=='welcome': welcome=c
                print('Ready:',ch)
        await g.edit(system_channel=welcome,system_channel_flags=discord.SystemChannelFlags(join_notifications=False,join_notification_replies=False))
        for catname,names,readers in [('07 — VOICE CHANNELS',['Campfire','Crystal Lake','Survival Lobby 1','Survival Lobby 2','Survival Lobby 3','AFK'],verified),('08 — STAFF ONLY',['Staff Meetings'],STAFF),('09 — DEVELOPMENT TEAM',['Developer Voice'],DEV)]:
            cat=discord.utils.get(g.categories,name=catname) or await g.create_category(catname,overwrites=access(g,roles,readers,readers,True))
            for name in names:
                cp=access(g,roles,readers,readers,True)
                c=discord.utils.get(cat.voice_channels,name=name)
                if c: await c.edit(overwrites=cp,user_limit=8 if 'Lobby' in name else 0)
                else: await g.create_voice_channel(name,category=cat,overwrites=cp,user_limit=8 if 'Lobby' in name else 0)
        obj=discord.Object(id=GUILD); bot.tree.copy_global_to(guild=obj); await bot.tree.sync(guild=obj)
        print('Setup complete. Keep this terminal open for ticket and moderation commands.')
    except Exception as e: print('Setup stopped:',e,'Fix permissions and restart to resume.')

bot.run(TOKEN)