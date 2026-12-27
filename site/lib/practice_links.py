"""Match published cloze quizzes to translation exercises by exact sentence."""
from collections import defaultdict


def completed_quiz_sentence(problem):
    """Fill a single literal blank, or return the already complete sentence."""
    sentence = problem.get("sentence_ja")
    choices = problem.get("choices")
    answer = problem.get("answer_index")
    if (not isinstance(sentence, str) or not sentence or not isinstance(choices, list)
            or type(answer) is not int or not 0 <= answer < len(choices)
            or not isinstance(choices[answer], str) or not choices[answer]):
        return None
    if sentence.count("___") > 1 or "_" in sentence.replace("___", ""):
        return None
    return sentence.replace("___", choices[answer], 1)


def match_practices(quizzes, readings):
    """Return reciprocal IDs for unambiguous cloze-to-translation matches."""
    quiz_by_sentence = defaultdict(list)
    reading_by_sentence = defaultdict(list)
    for quiz in quizzes:
        # A full-sentence translation quiz would repeat the reading exercise.
        sentence_template = quiz.get("sentence_ja")
        if (quiz.get("status") == "published" and isinstance(sentence_template, str)
                and "___" in sentence_template):
            sentence = completed_quiz_sentence(quiz)
            if sentence:
                quiz_by_sentence[sentence].append(quiz["id"])
    for reading in readings:
        if (reading.get("status") == "published" and reading.get("format") == "translation"
                and isinstance(reading.get("sentence_ja"), str) and reading["sentence_ja"]):
            reading_by_sentence[reading["sentence_ja"]].append(reading["id"])

    quiz_to_reading, reading_to_quiz = {}, {}
    for sentence, quiz_ids in quiz_by_sentence.items():
        reading_ids = reading_by_sentence.get(sentence, [])
        # Multiple exercises with the same sentence make the destination ambiguous.
        if len(quiz_ids) == len(reading_ids) == 1:
            quiz_id, reading_id = quiz_ids[0], reading_ids[0]
            quiz_to_reading[quiz_id] = reading_id
            reading_to_quiz[reading_id] = quiz_id
    return quiz_to_reading, reading_to_quiz
