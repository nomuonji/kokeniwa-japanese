"""Original public examples for Japanese reading category pages.

These examples are independent of the Kindle question explanations.
"""
from lib.render import esc
from lib.reading_topics import TOPICS

CASES = {
    "particles": {
        "title": "Read に and で in context",
        "intro": "First identify the action. に can mark a destination, while で can mark the place where an activity happens.",
        "examples": [
            [
                "駅に着いてから、駅で昼ご飯を食べた。",
                "Why does 駅 appear with two different particles?",
                "着く takes に for the destination. 食べる takes で for the place where the meal happens. The speaker arrived at the station and then ate lunch there."
            ],
            [
                "図書館で友達に本を渡した。",
                "Which phrase is the recipient, and which is the location?",
                "友達に marks the recipient of 渡した. 図書館で tells us where the handover happened. The book is marked by を."
            ]
        ],
        "related": [
            "te-form",
            "word-choice"
        ]
    },
    "verb-forms": {
        "title": "Distinguish past actions from intentions",
        "intro": "Read the verb ending before interpreting the rest of the sentence. A polite past form reports an event, while よう can express a decision or invitation.",
        "examples": [
            [
                "帰りにパンを買いました。",
                "Did the speaker buy bread already?",
                "買いました is the polite past of 買う. The sentence says the speaker bought bread on the way home."
            ],
            [
                "明日は少し早く出よう。",
                "Is the speaker reporting a past event?",
                "出よう is the volitional form of 出る. Here it suggests a decision or invitation to leave a little earlier tomorrow."
            ]
        ],
        "related": [
            "conditionals",
            "te-form"
        ]
    },
    "te-form": {
        "title": "Compare sequence and a continuing state",
        "intro": "Look at what follows the て-form and whether the verb describes an action or a change of state.",
        "examples": [
            [
                "窓を開けて、部屋を明るくした。",
                "What happened first?",
                "開けて connects opening the window to making the room brighter. 開ける takes 窓を as its object."
            ],
            [
                "窓が開いている。",
                "Is someone explicitly opening the window now?",
                "開いている describes the window being open. The sentence does not say who opened it or that someone is opening it now."
            ]
        ],
        "related": [
            "verb-forms",
            "particles"
        ]
    },
    "conditionals": {
        "title": "Read a condition and its result",
        "intro": "Mark the condition first. たら can introduce a situation after which a request applies, while と often describes a regular result.",
        "examples": [
            [
                "会場に着いたら、受付で名前を伝えてください。",
                "What should the listener do after arriving?",
                "着いたら sets the time for the request. The listener should give their name at reception after arriving at the venue."
            ],
            [
                "この鍵を回すと、ドアが開きます。",
                "Does the speaker ask the listener to open the door?",
                "回すと introduces the condition that produces the result. Turning the key opens the door."
            ]
        ],
        "related": [
            "verb-forms",
            "conjunctions"
        ]
    },
    "giving-receiving": {
        "title": "Trace who gives and who receives help",
        "intro": "The same event can be described from the helper's or the recipient's viewpoint. Check the particle attached to each person.",
        "examples": [
            [
                "姉が私に道を教えてくれた。",
                "Who helped whom?",
                "姉 is the helper. くれた presents the sister's action as a benefit to the speaker, who is marked by 私に."
            ],
            [
                "私は姉に道を教えてもらった。",
                "Who is the subject this time?",
                "私は makes the recipient the topic. 姉に identifies the person who gave the directions. The event can be the same as in the first sentence."
            ]
        ],
        "related": [
            "particles",
            "passive-causative"
        ]
    },
    "passive-causative": {
        "title": "Separate the actor from the person affected",
        "intro": "When a verb has several endings, identify who performs the action and who experiences or causes it.",
        "examples": [
            [
                "私は電車で足を踏まれた。",
                "Who stepped on whose foot?",
                "踏まれた is passive. The speaker's foot was stepped on; the person who stepped on it is not named."
            ],
            [
                "新人は店長に棚を拭かせられた。",
                "Who wiped the shelves, and who made them do it?",
                "拭かせられた is causative-passive. The new employee wiped the shelves because the manager made them do so."
            ]
        ],
        "related": [
            "giving-receiving",
            "particles"
        ]
    },
    "keigo": {
        "title": "Identify whose action is being respected",
        "intro": "Honorific and humble forms depend on who acts and who is speaking. Start with the subject and the relationship between the people.",
        "examples": [
            [
                "部長はもうお帰りになりました。",
                "Whose action does お帰りになる describe?",
                "The honorific form describes the manager's return. The sentence reports that the manager has already left for home or returned, depending on context."
            ],
            [
                "私は明日、先生のところへ伺います。",
                "Who is visiting whom?",
                "伺います is a humble form of visiting or going to see someone. Here the speaker will visit the teacher tomorrow."
            ]
        ],
        "related": [
            "giving-receiving",
            "verb-forms"
        ]
    }
}


def render(category, category_url):
    case = CASES.get(category)
    if not case:
        return ""
    examples = []
    for sentence, prompt, answer in case["examples"]:
        examples.append(
            f'<p>{esc(prompt)}</p><details><summary lang="ja">{esc(sentence)}</summary>'
            f'<p>{esc(answer)}</p></details>'
        )
    links = []
    for related in case["related"]:
        if related not in TOPICS:
            raise ValueError(f"Unknown related reading category: {related}")
        links.append(f'<li><a href="{esc(category_url(related))}">{esc(TOPICS[related]["title"])}</a></li>')
    return (
        f'<section class="scope-note"><h2>{esc(case["title"])}</h2>'
        f'<p>{esc(case["intro"])}</p>{"".join(examples)}'
        f'<h3>Related reading practice</h3><ul>{"".join(links)}</ul></section>'
    )
