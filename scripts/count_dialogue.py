
from collections import Counter
from html.parser import HTMLParser
import json
import re
from pathlib import Path
STORIES_DIR = Path(".")


OUTPUT_FILE = Path("translation-stats.json")


TRACKED = {
    "Rei": {"rei", "rei sakuma"},
    "Kaoru": {"kaoru", "kaoru hakaze"},
    "Koga": {"koga", "koga oogami"},
    "Adonis": {"adonis", "adonis otogari"},
    "Wataru": {"wataru", "wataru hibiki"},
    "HiMERU": {"himeru", "himeru"},
    "Souma": {"souma", "souma kanzaki"},
    "Keito": {"keito", "keito hasumi"},
    "Yuzuru": {"yuzuru", "yuzuru fushimi"},
    "Kuro": {"kuro", "kuro kiryu"},
    "Hajime": {"hajime", "hajime shino"},
    "Tomoya": {"tomoya", "tomoya mashiro"},
    "Mitsuru": {"mitsuru", "mitsuru tenma"},
    "Nagisa": {"nagisa", "nagisa ran"},
    "Hiyori": {"hiyori", "hiyori tomoe"},
    "Ibara": {"ibara", "ibara saegusa"},
    "Jun": {"jun", "jun sazanami"},


}


def clean(text):
    return re.sub(r"\s+", " ", text).strip()


def tracked_name(speaker):
    if not speaker:
        return None

    normalized = clean(speaker).casefold()

    for name, aliases in TRACKED.items():
        if normalized in aliases:
            return name

    return None


class StoryParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)

        self.oissu_depth = 0
        self.blockquote_depth = 0
        self.in_p = False
        self.bold_depth = 0

        self.p_parts = []
        self.bold_parts = []
        self.paragraphs = []


    def handle_starttag(self, tag, attrs):
        tag = tag.lower()
        attrs = dict(attrs)

        if tag == "div" and "oissu" in (
            attrs.get("class") or ""
        ).split():
            self.oissu_depth += 1

        elif self.oissu_depth and tag == "div":
            self.oissu_depth += 1

        elif self.oissu_depth and tag == "blockquote":
            self.blockquote_depth += 1

        elif (
            self.oissu_depth
            and self.blockquote_depth == 0
            and tag == "p"
        ):
            if self.in_p:
                self.finish_p()

            self.in_p = True
            self.p_parts = []
            self.bold_parts = []
            self.bold_depth = 0

        elif self.in_p and tag in ("b", "strong"):
            self.bold_depth += 1


    def handle_endtag(self, tag):
        tag = tag.lower()

        if self.in_p and tag in ("b", "strong"):
            if self.bold_depth:
                self.bold_depth -= 1

        elif self.in_p and tag == "p":
            self.finish_p()

        elif (
            self.oissu_depth
            and tag == "blockquote"
            and self.blockquote_depth
        ):
            self.blockquote_depth -= 1

        elif tag == "div" and self.oissu_depth:
            self.oissu_depth -= 1

    def handle_data(self, data):
        if self.in_p:
            self.p_parts.append(data)

            if self.bold_depth:
                self.bold_parts.append(data)
    def finish_p(self):
        text = clean("".join(self.p_parts))
        bold = clean("".join(self.bold_parts))

        if text:
            self.paragraphs.append((text, bold))
        self.in_p = False
        self.p_parts = []
        self.bold_parts = []
        self.bold_depth = 0
def speaker_label(bold_text):
    match = re.match(
        r"^\s*([^:：]+)\s*[:：]",
        bold_text
    )

    return clean(match.group(1)) if match else None
def main():
    if not STORIES_DIR.exists():
        raise SystemExit(
            f"Could not find {STORIES_DIR}. "
            "Check the folder containing your stories."
        )
    total = 0
    counts = Counter()
    files_scanned = 0

    for path in STORIES_DIR.rglob("*.html"):
        parser = StoryParser()

        parser.feed(
            path.read_text(
                encoding="utf-8",
                errors="replace"
            )
        )
        files_scanned += 1
        current_speaker = None

        for text, bold in parser.paragraphs:
            label = speaker_label(bold)

            if label:
                current_speaker = label
            total += 1

            character = tracked_name(current_speaker)

            if character:
                counts[character] += 1
    stats = {
        "total": total,
        "characters": {
            "Rei": counts["Rei"],
            "Kaoru": counts["Kaoru"],
            "Koga": counts["Koga"],
            "Adonis": counts["Adonis"],
            "Wataru": counts["Wataru"],
            "HiMERU": counts["HiMERU"],
            "Souma": counts["Souma"],
            "Keito": counts["Keito"],
            "Yuzuru": counts["Yuzuru"],
            "Kuro": counts["Kuro"],
            "Hajime": counts["Hajime"],
            "Tomoya": counts["Tomoya"],
            "Mitsuru": counts["Mitsuru"],
            "Nagisa": counts["Nagisa"],
            "Ibara": counts["Ibara"],
            "Jun": counts["Jun"],
            "Hiyori": counts["Hiyori"],

    

        },
        "files_scanned": files_scanned,
    }
    OUTPUT_FILE.write_text(
        json.dumps(stats, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8"
    )
    print(
        f"Counted {total} paragraphs "
        f"in {files_scanned} HTML files."
    )

if __name__ == "__main__":
    main()
