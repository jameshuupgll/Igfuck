import os
import time
import re
import json
import asyncio
from playwright.async_api import async_playwright

MOBILE_UA = "Mozilla/5.0 (Linux; Android 13; vivo V60) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Mobile Safari/537.36"

MOBILE_VIEWPORT = {"width": 412, "height": 915}

LAUNCH_ARGS = [
    "--disable-blink-features=AutomationControlled",
    "--disable-dev-shm-usage",
    "--no-sandbox",
    "--disable-gpu",
    "--disable-extensions",
    "--disable-sync",
    "--disable-background-networking",
    "--disable-background-timer-throttling",
    "--disable-renderer-backgrounding",
    "--mute-audio",
]

DM_SELECTOR = '[contenteditable="true"][role="textbox"]'

# Name changer ke liye hearts
HEARTS = ["💗", "💖", "💕", "💞", "💓", "💘", "💝", "❤️", "🧡", "💛", "💚", "💙", "💜", "🤍", "🖤", "🤎", "❣️", "💔", "❤️‍🔥", "❤️‍🩹"]

# Attack ke liye emojis
ATTACK_EMOJIS = ["😂", "🤣", "🥳", "🤪", "😡", "🥶", "🥸", "🤩", "🤤", "😇"]

def get_next_heart(cycle_index):
    return HEARTS[cycle_index % len(HEARTS)]

def get_next_attack_emoji(cycle_index):
    return ATTACK_EMOJIS[cycle_index % len(ATTACK_EMOJIS)]

def build_group_name(target, cycle_index):
    heart = get_next_heart(cycle_index)
    return f"{target} say James abbu <{heart}>"

ATTACK_TEMPLATE = """[ {target} ] 𓍯˚˖𓍢ִ໋‌֒✧˚.༘⋆ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛᴇʀ 𝐏ᴇ ִֶָ𓂃 ࣪˖˳·˖ ִֶָ ⋆⋆ ִֶָ˖·˳˖˖ ִֶָ་༘࿐ 𝐈ᴛɴᴇ 𝐑ᴇᴘᴛᴇ 𝐌ᴀʀᴜɴɢᴀ 𝐍ᴀ ˖˳·˖ ִֶָ ⋆⋆ ִֶָ˖·˳˖𓂃 ִֶָ𝐂ᴏᴍᴍɴᴀᴅ 𝐃ᴇɴᴀ 𝐁ʜᴜʟ 𝐉ᴀʏᴇɢᴀ 𝐑ᴀɴᴅʏᴄᴇִֶ <{emoji}>


ִֶ



























































































[ {target} ] 𓍯˚˖𓍢ִ໋‌֒✧˚.༘⋆ 𝐓ᴇʀʏ 𝐌ᴀᴀ 𝐊ɪ 𝐂ʜᴜᴛᴇʀ 𝐏ᴇ ִֶָ𓂃 ࣪˖˳·˖ ִֶָ ⋆⋆ ִֶָ˖·˳˖˖ ִֶָ་༘࿐ 𝐈ᴛɴᴇ 𝐑ᴇᴘᴛᴇ 𝐌ᴀʀᴜɴɢᴀ 𝐍ᴀ ˖˳·˖ ִֶָ ⋆⋆ ִֶָ˖·˳˖𓂃 ִֶָ𝐂ᴏᴍᴍɴᴀᴅ 𝐃ᴇɴᴀ 𝐁ʜᴜʟ 𝐉ᴀʏᴇɢᴀ 𝐑ᴀɴᴅʏᴄᴇִֶָ. <{emoji}>"""

def build_attack_message(target, cycle_index):
    emoji = get_next_attack_emoji(cycle_index)
    return ATTACK_TEMPLATE.replace("{target}", target).replace("{emoji}", emoji)

def sanitize_input(raw):
    if isinstance(raw, list):
        raw = " ".join(raw)
    return raw

async def init_page(page, url):
    init_success = False
    for init_try in range(3):
        try:
            await page.goto("https://www.instagram.com/", timeout=60000)
            await page.goto(url, timeout=60000)
            await page.wait_for_selector(DM_SELECTOR, timeout=30000)
            init_success = True
            break
        except Exception as init_e:
            print(f"Tab for {url[:30]}... try {init_try+1}/3 failed: {init_e}")
            if init_try < 2:
                await asyncio.sleep(2)
    return init_success

async def attack_task(tab_id, args, target, context, page, stop_event):
    print(f"Tab {tab_id} attack ready, target='{target}', starting infinite loop.")
    current_page = page
    cycle_start = time.time()
    cycle = 0

    while True:
        if stop_event.is_set():
            print(f"Tab {tab_id} stopped by user.")
            return

        elapsed = time.time() - cycle_start
        if elapsed >= 60:
            try:
                print(f"Tab {tab_id} reloading thread after {elapsed:.1f}s")
                await current_page.reload(timeout=60000)
                await current_page.wait_for_selector(DM_SELECTOR, timeout=30000)
            except Exception as reload_e:
                print(f"Tab {tab_id} reload failed: {reload_e}")
                raise Exception(f"Tab {tab_id} reload failed: {reload_e}")
            cycle_start = time.time()
            continue

        msg = build_attack_message(target, cycle)
        emoji = get_next_attack_emoji(cycle)

        send_success = False
        max_retries = 2
        for retry in range(max_retries):
            if stop_event.is_set():
                return
            try:
                if not await current_page.locator(DM_SELECTOR).is_visible():
                    print(f"Tab {tab_id} selector not visible retry {retry+1}/{max_retries}, pressing Enter.")
                    try:
                        await current_page.press(DM_SELECTOR, 'Enter')
                        await asyncio.sleep(0.2)
                    except:
                        pass
                    await asyncio.sleep(0.5)
                    continue

                await current_page.click(DM_SELECTOR)
                await current_page.fill(DM_SELECTOR, msg)
                await current_page.press(DM_SELECTOR, 'Enter')
                print(f"Tab {tab_id} sent attack cycle {cycle+1} (emoji: {emoji}) retry {retry+1}")
                send_success = True
                break
            except Exception as send_e:
                print(f"Tab {tab_id} send error retry {retry+1}/{max_retries}: {send_e}")
                if retry < max_retries - 1:
                    await asyncio.sleep(0.5)
                else:
                    print(f"Tab {tab_id} all retries failed, restarting.")
        if not send_success:
            raise Exception(f"Tab {tab_id} failed to send after {max_retries} retries")

        await asyncio.sleep(0.24)
        cycle += 1

async def change_group_name(page, new_name):
    try:
        try:
            header = page.locator('div[role="button"]').filter(has_text="say James abbu").first
            if await header.count() > 0:
                await header.click()
                await asyncio.sleep(1)
            else:
                info_btn = page.locator('svg[aria-label="Conversation information"], svg[aria-label="Chat details"], svg[aria-label="Details"]').first
                if await info_btn.count() > 0:
                    await info_btn.click()
                    await asyncio.sleep(1)
        except Exception as e:
            print(f"Info panel open error: {e}")

        edit_clicked = False
        edit_selectors = [
            'svg[aria-label="Edit"]',
            'svg[aria-label="Edit name"]',
            'button:has-text("Edit")',
            'div[role="button"]:has-text("Edit")',
        ]
        for sel in edit_selectors:
            try:
                btn = page.locator(sel).first
                if await btn.count() > 0 and await btn.is_visible():
                    await btn.click()
                    edit_clicked = True
                    await asyncio.sleep(1)
                    break
            except:
                continue

        if not edit_clicked:
            print("Edit button nahi mila - manually check karein")
            return False

        name_input = page.locator('input[type="text"], input[name="name"], textarea').first
        if await name_input.count() == 0:
            print("Name input field nahi mila")
            return False

        await name_input.click()
        await name_input.fill("")
        await name_input.fill(new_name)
        await asyncio.sleep(0.5)

        save_selectors = [
            'button:has-text("Done")',
            'button:has-text("Save")',
            'div[role="button"]:has-text("Done")',
            'div[role="button"]:has-text("Save")',
        ]
        for sel in save_selectors:
            try:
                btn = page.locator(sel).first
                if await btn.count() > 0:
                    await btn.click()
                    await asyncio.sleep(1)
                    print(f"Group name changed to: {new_name}")
                    return True
            except:
                continue

        print("Save button nahi mila")
        return False
    except Exception as e:
        print(f"Group name change error: {e}")
        return False

async def name_changer_task(tab_id, args, target, context, page, stop_event):
    cycle = 0
    print(f"Tab {tab_id}: Name changer started for target '{target}'")
    while not stop_event.is_set():
        new_name = build_group_name(target, cycle)
        print(f"Tab {tab_id}: Cycle {cycle+1} → {new_name}")

        success = await change_group_name(page, new_name)
        if not success:
            print(f"Tab {tab_id}: Name change failed, retry in 5s")
            await asyncio.sleep(5)
            continue

        cycle += 1
        delay = 3 + (cycle % 3)
        for _ in range(delay * 2):
            if stop_event.is_set():
                return
            await asyncio.sleep(0.5)

    print(f"Tab {tab_id}: Name changer stopped")

async def run_task(task_id, session_file, group_url, task_type, payload, stop_event, proxy=None):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True, args=LAUNCH_ARGS)
        context_kwargs = dict(
            storage_state=session_file,
            user_agent=MOBILE_UA,
            viewport=MOBILE_VIEWPORT,
            is_mobile=True,
            has_touch=True,
            device_scale_factor=2,
            color_scheme="dark",
        )
        if proxy:
            context_kwargs["proxy"] = proxy
        context = await browser.new_context(**context_kwargs)
        page = await context.new_page()
        try:
            ok = await init_page(page, group_url)
            if not ok:
                raise Exception("Page init failed")

            if task_type == "attack":
                target = payload["target"]
                await attack_task(task_id, None, target, context, page, stop_event)
            elif task_type == "name_changer":
                target = payload["target"]
                await name_changer_task(task_id, None, target, context, page, stop_event)
            else:
                raise Exception(f"Unknown task type: {task_type}")
        finally:
            try:
                await page.close()
            except:
                pass
            try:
                await context.close()
            except:
                pass
            await browser.close()
