#!/usr/bin/env python3

import json
import re
from pathlib import Path
from pathlib import Path

TOOLS_DIR = Path(__file__).resolve().parent
ROOT = TOOLS_DIR.parent

print("TOOLS_DIR =", TOOLS_DIR)
print("ROOT      =", ROOT)
print("EXISTS    =", ROOT.exists())
ROOT = Path(__file__).resolve().parent.parent
OUTPUT_FILE = ROOT / "recipes.json"

recipes = []

recipe_files = [
    f for f in ROOT.rglob("*.html")
    if f.name.lower() != "index.html"
    and "tools" not in f.parts
]

for html_file in recipe_files:

    print(f"Processing {html_file.name}")

    try:

        html = html_file.read_text(
            encoding="utf-8",
            errors="ignore"
        )

        recipe = None

        #
        # Preferred format:
        #
        # <script type="application/json" id="recipe-meta">
        #
        recipe_meta_match = re.search(
            r'<script[^>]*id=["\']recipe-meta["\'][^>]*>(.*?)</script>',
            html,
            re.IGNORECASE | re.DOTALL
        )

        if recipe_meta_match:

            recipe = json.loads(
                recipe_meta_match.group(1)
            )

            recipes.append({
                "title":
                    recipe.get("title", html_file.stem),

                "category":
                    recipe.get(
                        "category",
                        html_file.parent.name
                    ),

                "description":
                    recipe.get(
                        "description",
                        ""
                    ),

                "keywords":
                    ", ".join(
                        recipe.get(
                            "keywords",
                            []
                        )
                    ) if isinstance(
                        recipe.get("keywords"),
                        list
                    ) else recipe.get(
                        "keywords",
                        ""
                    ),

                "featured":
                    recipe.get(
                        "featured",
                        False
                    ),

                "emoji":
                    recipe.get(
                        "emoji",
                        "🍽️"
                    ),

                "image":
                    recipe.get(
                        "image",
                        ""
                    ),

                "path":
                    html_file.relative_to(ROOT)
                             .as_posix()
            })

            continue

        #
        # Fallback Schema.org Recipe
        #
        ld_json_matches = re.findall(
            r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
            html,
            re.IGNORECASE | re.DOTALL
        )

        for block in ld_json_matches:

            try:

                data = json.loads(block)

                if isinstance(data, dict):

                    if data.get("@type") == "Recipe":

                        recipes.append({
                            "title":
                                data.get(
                                    "name",
                                    html_file.stem
                                ),

                            "category":
                                data.get(
                                    "recipeCategory",
                                    data.get(
                                        "category",
                                        html_file.parent.name
                                    )
                                ),

                            "description":
                                data.get(
                                    "description",
                                    ""
                                ),

                            "keywords":
                                data.get(
                                    "keywords",
                                    ""
                                ),

                            "featured":
                                False,

                            "emoji":
                                "🍽️",

                            "image":
                                data.get(
                                    "image",
                                    ""
                                ),

                            "path":
                                html_file.relative_to(ROOT)
                                         .as_posix()
                        })

                        break

            except Exception:
                pass

    except Exception as ex:
        print(
            f"ERROR: {html_file.name}: {ex}"
        )

recipes.sort(
    key=lambda r: (
        not r.get("featured", False),
        r["title"].lower()
    )
)

OUTPUT_FILE.write_text(
    json.dumps(
        recipes,
        indent=2,
        ensure_ascii=False
    ),
    encoding="utf-8"
)

print()
print(f"Generated {OUTPUT_FILE}")
print(f"Recipes found: {len(recipes)}")