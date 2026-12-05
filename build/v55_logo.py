"""v55：将网站两处品牌 Logo（浏览器标签页图标与左上角导航栏图标）换为浅蓝白小眼睛知更鸟矢量图标，
保留「知更 · 刘看山收藏助手」主副标题不变。"""
import base64
import sys


def rep(s, old, new, count=1):
    n = s.count(old)
    if n != count:
        sys.exit(f"v55 anchor {n} != {count}: {old[:80]!r}")
    return s.replace(old, new)


OLD_FOX_B64 = (
    "PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjAgMCA0OCA0OCIg"
    "ZmlsbD0ibm9uZSIgcm9sZT0iaW1nIiBhcmlhLWxhYmVsPSLor7vkuabnmoTnmb3oibLljJfmnoHni5Ai"
    "PgogIDxyZWN0IHdpZHRoPSI0OCIgaGVpZ2h0PSI0OCIgcng9IjE1IiBmaWxsPSIjZThlZmZmIi8+CiAg"
    "PGcgc3Ryb2tlPSIjMjAzMjRjIiBzdHJva2UtbGluZWpvaW49InJvdW5kIiBzdHJva2UtbGluZWNhcD0i"
    "cm91bmQiPgogICAgPHBhdGggZD0iTTE5IDIwYzAtNCAxLTkgMy0xMyAyIDMgNCA2IDUgMTAgMi01IDQt"
    "OSA4LTEzbC0xIDE1YzQgNCA2IDEwIDQgMTVsMiAyLTQgMWMtNCA0LTEzIDUtMjAgMC0zLTItNC01LTYt"
    "Ni0zLTEtNS0yLTUtNSA2LTEgOS0zIDE0LTZaIiBmaWxsPSIjZmZmZWZhIiBzdHJva2Utd2lkdGg9IjEu"
    "NyIvPgogICAgPHBhdGggZD0ibTIxIDE4IDEtNyAzIDZtNC0xIDQtNy0xIDgiIGZpbGw9IiNkNGUxZjki"
    "IHN0cm9rZT0ibm9uZSIvPgogICAgPHBhdGggZD0ibTYgMjYgNS0xYzAgMi0xIDMtMyA0WiIgZmlsbD0i"
    "IzIwMzI0YyIgc3Ryb2tlLXdpZHRoPSIxIi8+CiAgICA8ZWxsaXBzZSBjeD0iMTkuNCIgY3k9IjI1LjIi"
    "IHJ4PSIxLjUiIHJ5PSIyIiBmaWxsPSIjMjAzMjRjIiBzdHJva2U9Im5vbmUiLz4KICAgIDxwYXRoIGQ9"
    "Im0xNy44IDIxLjcgMy4xLS43bS05IDEwLjMgMy42LS41IiBzdHJva2Utd2lkdGg9IjEuMSIvPgogICAg"
    "PHBhdGggZD0iTTIxIDM4YzQgMSA5IDAgMTMtMmwxIDMtMTIgNFoiIGZpbGw9IiMzMjYzZTYiIHN0cm9r"
    "ZS13aWR0aD0iMS4yIi8+CiAgICA8cGF0aCBkPSJtMjYgNDEgMiA1IDMtNiIgZmlsbD0iIzMyNjNlNiIg"
    "c3Ryb2tlLXdpZHRoPSIxLjIiLz4KICA8L2c+Cjwvc3ZnPgo="
)

BIRD_SVG = "\n".join([
    '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 48 48" fill="none"'
    ' role="img" aria-label="知更蓝白小鸟图标">',
    '  <rect width="48" height="48" rx="14" fill="#EAF2FF"/>',
    '  <g transform="translate(2.9, 2.6) scale(0.88)" stroke="#20324C"'
    ' stroke-linejoin="round" stroke-linecap="round">',
    '    <path d="M21.2 35.0H28.6V43.8L24.9 40.5L21.2 43.8Z"'
    ' fill="#1D76F2" stroke-width="1.35"/>',
    '    <path d="M14.4 28.5L7.6 31.6C6.7 32.0 7.1 33.2 8.5 33.0L11.0 32.3'
    'C10.6 33.4 11.7 33.9 13.1 33.1L16.4 30.7Z" fill="#8CC5FA" stroke-width="1.35"/>',
    '    <path d="M26.8 10.4C26.7 7.1 24.9 5.0 24.1 5.7C23.5 6.2 23.9 7.9 24.5 9.1'
    'C22.7 7.5 20.7 7.8 20.9 9.0C21.1 10.0 22.4 10.6 23.6 10.8'
    'C18.2 12.1 13.8 17.5 12.2 25.2C11.5 28.8 14.5 34.8 24.4 35.0'
    'C33.4 35.0 37.6 29.8 37.4 23.6C37.2 16.4 32.8 11.0 26.8 10.4Z"'
    ' fill="#8CC5FA" stroke="none"/>',
    '    <path d="M34.3 14.4C31.5 15.1 29.2 14.1 26.8 15.0'
    'C24.2 16.0 23.8 19.1 25.3 21.5C23.7 23.8 24.1 31.5 31.0 32.0'
    'C33.3 32.2 34.9 31.4 35.8 30.2C37.0 28.3 37.5 26.0 37.4 23.6'
    'C37.3 19.8 36.1 16.6 34.3 14.4Z" fill="#FFFFFF" stroke="none"/>',
    '    <path d="M26.8 10.4C26.7 7.1 24.9 5.0 24.1 5.7C23.5 6.2 23.9 7.9 24.5 9.1'
    'C22.7 7.5 20.7 7.8 20.9 9.0C21.1 10.0 22.4 10.6 23.6 10.8'
    'C18.2 12.1 13.8 17.5 12.2 25.2C11.5 28.8 14.5 34.8 24.4 35.0'
    'C33.4 35.0 37.6 29.8 37.4 23.6C37.2 16.4 32.8 11.0 26.8 10.4Z"'
    ' fill="none" stroke-width="1.4"/>',
    '    <path d="M19.5 20.8C22.6 20.2 24.0 23.2 22.8 26.8'
    'C21.6 30.1 17.3 31.3 12.2 30.5" fill="#8CC5FA" stroke-width="1.35"/>',
    '    <path d="M16.2 25.5L12.7 29.2M18.0 27.3L14.2 30.3" stroke-width="1.3"/>',
    '    <circle cx="27.8" cy="17.9" r="1.15" fill="#20324C" stroke="none"/>',
    '    <path d="M32.1 18.2L34.6 16.7L38.0 18.2L34.6 19.6Z"'
    ' fill="#8CC5FA" stroke-width="1.15"/>',
    '    <path d="M23.4 34.9L24.0 36.3M23.8 35.4L25.4 36.5'
    'M27.6 34.7L28.2 35.9M28.1 35.3L30.2 36.0M28.1 35.4L29.1 36.6"'
    ' stroke-width="1.25"/>',
    '  </g>',
    '</svg>',
]) + "\n"

NEW_BIRD_B64 = base64.b64encode(BIRD_SVG.encode("utf-8")).decode("ascii")


def apply(s):
    old_uri = "data:image/svg+xml;base64," + OLD_FOX_B64
    new_uri = "data:image/svg+xml;base64," + NEW_BIRD_B64
    return rep(s, old_uri, new_uri, count=2)
