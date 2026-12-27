"""Editorial introductions for the public sentence practice categories.

Examples refer to the public question bank. Detailed explanations remain in the
Kindle edition and are never loaded by this module.
"""

TOPICS = {
    "particles": {
        "title": "Japanese Particle Reading Practice",
        "description": "Practice reading Japanese particles such as を, に and で in sentences, with questions and English answers.",
        "intro": "Follow the relationship between the action and the words around it. Start by asking what is acted on, where an action happens, and where someone is going. Read the whole sentence before choosing a meaning for a particle.",
        "examples": [
            (1, "What did the speaker see? Find the word marked by を before checking the English."),
            (2, "The library is a place. Is it a destination, or the place where studying happens?"),
        ],
    },
    "verb-forms": {
        "title": "Japanese Verb Form Reading Practice",
        "description": "Read Japanese verb forms in context, including polite negatives, past forms and the volitional form. Check English answers.",
        "intro": "Look at the verb ending before translating the rest of the sentence. Compare a polite negative with a past event, then notice when a speaker is talking about a plan.",
        "examples": [
            (5, "Does the speaker say they eat meat or that they do not?"),
            (15, "Is watching the movie a completed event or something the speaker is considering?"),
        ],
    },
    "word-choice": {
        "title": "Japanese Word Choice Reading Practice",
        "description": "Compare Japanese words such as あげる and くれる or 知る and 分かる through sentence practice with English answers.",
        "intro": "Similar dictionary translations can hide differences in viewpoint. For each sentence, identify who benefits or what the speaker understands, then compare the English answer with your first reading.",
        "examples": [
            (6, "Who gave the present, and who received it?"),
            (12, "What does the speaker say they do not understand?"),
        ],
    },
    "te-form": {
        "title": "Japanese て-form Reading Practice",
        "description": "Practice Japanese て-form sentences for states, permission and sequence, then check their natural English answers.",
        "intro": "Read past the て-form to see what follows it. Expressions about permission, a continuing state and the order of actions can start with the same verb form.",
        "examples": [
            (7, "Does the sentence describe a move to Tokyo or where the sister lives now?"),
            (26, "What permission is the speaker asking for?"),
        ],
    },
    "conditionals": {
        "title": "Japanese Conditional Reading Practice",
        "description": "Read Japanese conditionals with たら, と, なら and ば in context. Check the English answer for each example.",
        "intro": "Find the condition and the result in each sentence. A button producing a ticket and a request to call after arriving have different relationships between the two events.",
        "examples": [
            (8, "When should the listener call?"),
            (29, "What happens when the button is pressed?"),
        ],
    },
    "keigo": {
        "title": "Japanese Keigo Reading Practice",
        "description": "Practice reading Japanese honorific and humble expressions in context, with English answers for workplace sentences.",
        "intro": "Ask whose action is being described and who is speaking. Workplace sentences often change the verb to show respect for another person's action or to present the speaker's own action humbly.",
        "examples": [
            (9, "Whose arrival is being discussed?"),
            (18, "Who will carry the materials?"),
        ],
    },
    "passive-causative": {
        "title": "Japanese Passive and Causative Practice",
        "description": "Read Japanese passive, causative and causative-passive sentences and check who acts or is affected in the English answer.",
        "intro": "Track who acts, who is affected and whether someone causes another person to act. In longer verb forms, the person describing the experience may be affected by somebody else's decision.",
        "examples": [
            (10, "Whose foot was stepped on?"),
            (31, "Who made whom eat the vegetables?"),
        ],
    },
    "counters": {
        "title": "Japanese Counter Reading Practice",
        "description": "Practice Japanese counters for people, long objects, days and floors through sentences with natural English answers.",
        "intro": "Identify what is being counted before reading the number. Counters for people, long objects, periods of time and building floors tell you different things about the quantity.",
        "examples": [
            (11, "How many students are in the classroom?"),
            (34, "What objects does the speaker ask for, and how many?"),
        ],
    },
    "giving-receiving": {
        "title": "Japanese Giving and Receiving Practice",
        "description": "Read Japanese sentences with てもらう, てくれる and related expressions, checking who does the action for whom.",
        "intro": "Trace the action from the person doing it to the person receiving the help. The English translation may use a different subject, so check the relationship before translating.",
        "examples": [
            (13, "Who corrected the essay, and who received that help?"),
            (33, "Who showed the speaker the way?"),
        ],
    },
    "conjunctions": {
        "title": "Japanese Conjunction Reading Practice",
        "description": "Practice reading Japanese connectors such as のに, ので and ながら in context, with English answers.",
        "intro": "Separate the ideas on either side of a connector. Decide whether they express an unexpected result, a reason, simultaneous actions or a list of reasons.",
        "examples": [
            (14, "Why is the result surprising after taking the medicine?"),
            (36, "Which two activities happened at the same time?"),
        ],
    },
    "comparisons": {
        "title": "Japanese Comparison Reading Practice",
        "description": "Read Japanese comparisons with より, ほど and 一番, and check what is being compared in the English answer.",
        "intro": "Find the reference point before translating a comparison. A sentence may compare two things, pick one from a group or give an approximate amount.",
        "examples": [
            (17, "Which winter is used as the reference point?"),
            (35, "Which form of travel is described as cheaper?"),
        ],
    },
    "reading-comprehension": {
        "title": "Japanese Sentence Comprehension Practice",
        "description": "Practice interpreting Japanese sentence meaning in context, including わけではない, ことになった and はずだった.",
        "intro": "A sentence can qualify a statement, report a decision or describe an expectation. Try to state what the speaker is and is not claiming before checking the translation.",
        "examples": [
            (19, "Does the speaker dislike Japanese food, or object to eating it every day?"),
            (53, "What was expected, and what happened instead?"),
        ],
    },
    "social texts": {
        "title": "Japanese Public Notices Reading Practice",
        "description": "Read formal Japanese sentences about public notices, participation and decisions, with natural English answers.",
        "intro": "Formal notices often define who can participate or explain a decision. Look for the scope of a rule and any conditions before deciding what the sentence permits.",
        "examples": [
            (152, "Does the training require prior experience?"),
            (153, "Does the course impose an age restriction?"),
        ],
    },
    "stance and evaluation": {
        "title": "Japanese Stance and Evaluation Practice",
        "description": "Practice reading Japanese judgments and qualified opinions, with English answers that preserve the speaker's position.",
        "intro": "Notice when a speaker accepts one point while qualifying another. The position may depend on a condition or on evidence that still needs checking.",
        "examples": [
            (161, "What does the speaker trust, and what still needs checking?"),
            (162, "What remains necessary even when someone opposes the idea?"),
        ],
    },
    "dense sentences": {
        "title": "Long Japanese Sentence Reading Practice",
        "description": "Practice reading longer Japanese sentences by finding the main statement and its modifiers. Check the English answers.",
        "intro": "Find the main statement first, then attach the words that describe its subject or object. Long modifiers can contain actions of their own, so check who performs each action.",
        "examples": [
            (171, "What will be announced, and what has the committee been considering?"),
            (174, "Which question does the sentence place the emphasis on?"),
        ],
    },
    "discourse and implication": {
        "title": "Japanese Discourse and Implication Practice",
        "description": "Read Japanese sentences with concession, contrast and implied judgments. Check natural English answers in context.",
        "intro": "Look for a contrast between what is acknowledged and what the speaker concludes. Expressions of uncertainty or emphasis can change how strongly a claim should be read.",
        "examples": [
            (181, "Are the problems serious enough to stop the plan now?"),
            (182, "How does the speaker distinguish criticism from concern?"),
        ],
    },
    "integrated reading": {
        "title": "Integrated Japanese Reading Practice",
        "description": "Combine Japanese grammar, context and tone in sentence reading practice, with natural English answers.",
        "intro": "Read each sentence as a complete message. Identify the time, condition or judgment that changes its meaning, then compare your interpretation with the English answer.",
        "examples": [
            (191, "When does the change to the counter's service take effect?"),
            (193, "What would have to happen for the speaker to change their judgment?"),
        ],
    },
}
