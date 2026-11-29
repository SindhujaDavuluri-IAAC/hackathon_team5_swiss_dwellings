"""Regenerate the final diagrams from the implemented app flow.

Run from the repository root with the project's Python environment:
    python 04_final/diagrams/generate_diagrams.py

Only the three diagram PNGs in this folder are written.
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

HERE = Path(__file__).resolve().parent
NAVY = "#123b55"
BLUE = "#386fa4"
SKY = "#eaf4fb"
ORANGE = "#e86a10"
TEAL = "#268a82"
INK = "#263f52"
MUTED = "#536f83"
WHITE = "#ffffff"
PAPER = "#f4f8fb"
LINE = "#c9dae5"
RED = "#b23c30"

plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.facecolor": PAPER})


def canvas(width, height, title, subtitle):
    fig, ax = plt.subplots(figsize=(width, height), facecolor=PAPER)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    ax.text(3, 96, title, color=NAVY, fontsize=22, fontweight="bold", va="top")
    ax.text(3, 91.8, subtitle, color=MUTED, fontsize=10.5, va="top")
    return fig, ax


def box(ax, x, y, w, h, title, detail="", color=BLUE, fill=WHITE, fs=10):
    ax.add_patch(FancyBboxPatch(
        (x, y), w, h, boxstyle="round,pad=0.45,rounding_size=1.4",
        facecolor=fill, edgecolor=color, linewidth=1.4, zorder=2,
    ))
    ax.text(x + w / 2, y + h * (0.68 if detail else 0.5), title,
            color=color, fontsize=fs + 1, fontweight="bold",
            ha="center", va="center", zorder=3)
    if detail:
        ax.text(x + w / 2, y + h * 0.30, detail, color=INK, fontsize=fs,
                ha="center", va="center", linespacing=1.35, zorder=3)


def arrow(ax, a, b, label="", color=BLUE, dashed=False, label_xy=None, fs=9):
    ax.add_patch(FancyArrowPatch(
        a, b, arrowstyle="-|>", mutation_scale=13, linewidth=1.35,
        linestyle="--" if dashed else "-", color=color, zorder=3,
    ))
    if label:
        x, y = label_xy if label_xy else ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 1.0)
        ax.text(x, y, label, fontsize=fs, color=color, ha="center", va="center",
                bbox={"facecolor": PAPER, "edgecolor": "none", "pad": 1.8}, zorder=4)


def finish(fig, name):
    fig.savefig(HERE / name, dpi=175, bbox_inches="tight", facecolor=PAPER)
    plt.close(fig)


def sequence():
    fig, ax = canvas(19, 16, "Sequence diagram",
                     "Current implementation · solid = request / operation   ·   dashed = response   ·   time flows down")
    participants = [
        (8, "Browser", "User interface"),
        (29, "Pages Functions", "Auth + prediction API"),
        (50, "Accounts D1", "Users + sessions"),
        (71, "Render", "Gradio + ONNX"),
        (92, "Results D1", "Predictions"),
    ]
    for x, name, detail in participants:
        box(ax, x - 7.5, 82.7, 15, 6, name, detail, fs=8.5)
        ax.plot([x, x], [82.7, 5.2], color="#a9bfce", linewidth=1.0,
                linestyle=(0, (4, 4)), zorder=1)

    # The browser chooses exactly one login path. D1 validates and stores sessions.
    ax.add_patch(Rectangle((1, 64.7), 57, 15.2, facecolor="none",
                           edgecolor=LINE, linewidth=1))
    ax.text(2, 79.1, "alt  Sign in with either team password or personal account",
            color=NAVY, fontsize=9.5, fontweight="bold", va="center")
    arrow(ax, (8, 76), (29, 76), "POST /api/team-login  {password}", label_xy=(18.5, 77.2), fs=8.5)
    arrow(ax, (8, 73.4), (29, 73.4), "or POST /api/login  {email, password}", label_xy=(18.5, 74.5), fs=8.3)
    arrow(ax, (29, 71), (50, 71), "Check rate limit; store session", label_xy=(39.5, 72.1), fs=8.2)
    arrow(ax, (50, 68.7), (29, 68.7), "D1 result", dashed=True, label_xy=(39.5, 69.8), fs=8.5)
    arrow(ax, (29, 66.2), (8, 66.2), "200 + HttpOnly cookie / 401", dashed=True, label_xy=(18.5, 67.3), fs=8.5)
    ax.text(2, 63.3, "New user: POST /api/register checks the password rules and stores a user before issuing a session.",
            color=MUTED, fontsize=8.5, va="center")

    arrow(ax, (8, 59.5), (29, 59.5), "POST /api/predict  {24 features, goals} + cookie",
          label_xy=(18.5, 60.7), fs=8.2)
    arrow(ax, (29, 56.8), (50, 56.8), "SELECT session by token hash", label_xy=(39.5, 57.9), fs=8.2)
    arrow(ax, (50, 54.2), (29, 54.2), "Valid session / no session", dashed=True, label_xy=(39.5, 55.3), fs=8.3)
    ax.text(30, 51.7, "Pages validates inputs; unauthenticated → 401; invalid → 400",
            fontsize=8.5, color=MUTED, va="center")
    arrow(ax, (29, 48), (71, 48), "POST /gradio_api/call/predict  {JSON input}",
          label_xy=(50, 49.3), fs=8.5)
    arrow(ax, (71, 45.2), (29, 45.2), "{event_id}", dashed=True, label_xy=(50, 46.3), fs=8.5)
    arrow(ax, (29, 42.4), (71, 42.4), "GET /gradio_api/call/predict/{event_id}",
          label_xy=(50, 43.6), fs=8.5)
    ax.text(73, 39.6, "Standardize → reconstruct\nscore → filter + rank matches",
            fontsize=8.3, color=INK, va="center", linespacing=1.3)
    arrow(ax, (71, 36.6), (29, 36.6), "event: complete  {score, threshold, errors, matches}",
          dashed=True, label_xy=(50, 37.8), fs=8.2)
    arrow(ax, (29, 32.8), (92, 32.8), "INSERT INTO predictions  {input, score, result}",
          label_xy=(60.5, 34), fs=8.4)
    arrow(ax, (92, 29.9), (29, 29.9), "Insert acknowledged", dashed=True, label_xy=(60.5, 31), fs=8.5)
    arrow(ax, (29, 26.6), (8, 26.6), "200  {id, input, score, threshold, matches}",
          dashed=True, label_xy=(18.5, 27.9), fs=8.2)
    ax.add_patch(Rectangle((2, 11.3), 96, 11.7, facecolor=WHITE, edgecolor=LINE, linewidth=1))
    ax.text(3, 21.3, "Failure responses", color=NAVY, fontsize=10, fontweight="bold", va="center")
    ax.text(3, 18.1, "Wrong credentials → 401  ·  Render error / 120 s timeout → 503 with retry message",
            color=INK, fontsize=9, va="center")
    ax.text(3, 15.4, "D1 insert failure → 503  ·  no matches → 200 with an empty matches list",
            color=INK, fontsize=9, va="center")
    ax.text(3, 12.8, "History is not exposed: authenticated GET /api/history returns 404.",
            color=MUTED, fontsize=8.8, va="center")
    finish(fig, "sequence.png")


def system():
    fig, ax = canvas(17, 10, "System diagram",
                     "Requests and responses for the running app · arrows describe data actually exchanged")
    box(ax, 3, 58, 18, 15, "Browser", "Account / team login\n24 features + search goals", fs=9.5)
    box(ax, 40, 58, 20, 15, "Cloudflare Pages", "Static UI + Functions\nAuth, validation, API", color=ORANGE, fs=9.5)
    box(ax, 79, 58, 18, 15, "Render", "Gradio + ONNX model\nCatalog search", fs=9.5)
    box(ax, 20, 19, 19, 15, "Accounts D1", "User and session hashes\nSeparate database", color=TEAL, fs=9.5)
    box(ax, 58, 19, 18, 15, "Results D1", "Saved input + output\nNo public history", color=TEAL, fs=9.5)
    box(ax, 81, 19, 16, 15, "Hugging Face", "Published model\nand reference catalog", fs=9.3)
    arrow(ax, (21, 69), (40, 69), "Credentials / features + goals", label_xy=(30.5, 71.4), fs=8.5)
    arrow(ax, (40, 62), (21, 62), "Cookie / score + matches", dashed=True, label_xy=(30.5, 59.5), fs=8.5)
    arrow(ax, (60, 69), (79, 69), "JSON input", label_xy=(69.5, 71.4))
    arrow(ax, (79, 62), (60, 62), "Score, threshold, errors, matches", dashed=True, label_xy=(69.5, 59.5), fs=8.0)
    arrow(ax, (44, 58), (33, 34), "Read / write sessions", color=TEAL, label_xy=(32, 47), fs=8.2)
    arrow(ax, (29, 34), (40, 58), "Session result", color=TEAL, dashed=True, label_xy=(23, 43), fs=8.2)
    arrow(ax, (55, 58), (64, 34), "INSERT prediction", color=TEAL, label_xy=(65, 48), fs=8.5)
    arrow(ax, (72, 34), (59, 58), "Save acknowledged", color=TEAL, dashed=True, label_xy=(75, 41.5), fs=8)
    arrow(ax, (86.5, 58), (86.5, 34), "GET files\nif absent", color=BLUE, label_xy=(82, 47), fs=8)
    arrow(ax, (91.5, 34), (91.5, 58), "ONNX + catalog",
          color=BLUE, dashed=True, label_xy=(94, 46), fs=8)
    ax.text(3, 5, "The two D1 databases are separate. No CSV or uploaded files are sent to the website.",
            color=MUTED, fontsize=10)
    finish(fig, "system.png")


def user_flow():
    fig, ax = canvas(18, 15, "User flow",
                     "Decision points and user-visible outcomes · current behavior, before the Render wake-up fix")

    def decision(cx, cy, w, h, text):
        ax.add_patch(Polygon([(cx, cy+h/2), (cx+w/2, cy), (cx, cy-h/2), (cx-w/2, cy)],
                             facecolor=WHITE, edgecolor=ORANGE, linewidth=1.6, zorder=2))
        ax.text(cx, cy, text, color=NAVY, fontsize=9.5, fontweight="bold",
                ha="center", va="center", linespacing=1.2, zorder=3)

    box(ax, 40, 81, 20, 6, "Open app", "Login / sign up / team access", fs=8.6)
    decision(50, 72, 17, 7, "Credentials\nvalid?")
    box(ax, 72, 69, 24, 7, "No: login error", "Wrong team or account password\n→ correct and retry", color=RED, fs=8.3)
    arrow(ax, (58.5,72),(72,72.5),"No",color=RED,label_xy=(65,74),fs=8.5)
    arrow(ax, (50,81),(50,75.5),"",fs=8.5)
    box(ax, 37, 59, 26, 6, "Select apartment / edit features", "Choose goals and number of matches", fs=8.5)
    arrow(ax, (50,68.5),(50,65),"Yes",label_xy=(53,67),fs=8.5)
    decision(50, 51, 20, 7, "Measurements\nvalid?")
    box(ax, 72, 48, 24, 7, "No: input error", "Correct missing / invalid values", color=RED, fs=8.3)
    arrow(ax,(60,51),(72,51.5),"No",color=RED,label_xy=(66,53),fs=8.5)
    arrow(ax,(50,59),(50,54.5))
    box(ax, 37, 39, 26, 6, "Send analysis", "“Evaluating apartment profile...”", color=ORANGE, fs=8.5)
    arrow(ax,(50,47.5),(50,45),"Yes",label_xy=(53,46.5),fs=8.5)
    decision(50, 31, 19, 7, "Model responds\nand save succeeds?")
    box(ax, 72, 27, 24, 9, "No: analysis error", "After failure / timeout: wait\nand retry manually", color=RED, fs=8.1)
    arrow(ax,(59.5,31),(72,31.5),"No",color=RED,label_xy=(66,33),fs=8.5)
    arrow(ax,(50,39),(50,34.5))
    box(ax, 4, 18, 28, 7, "See score + feature errors", "Compare score with threshold", fs=8.5)
    arrow(ax,(45,28),(19,25),"Yes: result saved",label_xy=(30,28.8),fs=8.2)
    decision(50, 20, 19, 7, "Matches\nfound?")
    box(ax, 70, 18, 26, 7, "No matches", "Relax a goal and evaluate again", color=RED, fs=8.3)
    arrow(ax,(59.5,20),(70,21.5),"No",color=RED,label_xy=(65,23),fs=8.5)
    arrow(ax,(32,21.5),(40.5,20),"Explore",label_xy=(36,23.5),fs=8.2)
    box(ax, 36, 5, 28, 7, "See available matches", "1–5 returned; compare features", color=TEAL, fs=8.5)
    arrow(ax,(50,16.5),(50,12),"Yes",color=TEAL,label_xy=(53,14.5),fs=8.5)
    finish(fig, "user_flow.png")


if __name__ == "__main__":
    sequence()
    system()
    user_flow()
    print("Generated system.png, user_flow.png and sequence.png")
