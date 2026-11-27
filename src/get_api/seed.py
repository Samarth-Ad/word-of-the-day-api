from get_api.database import get_connection, init_db

WORDS = [
    ("Abate", "Become less intense", "The storm began to abate."),
    ("Benevolent", "Kind and helpful", "She was a benevolent leader."),
    ("Candid", "Honest and direct", "He gave a candid response."),
    ("Diligent", "Careful and hardworking", "She is a diligent student."),
    ("Eloquent", "Fluent and persuasive", "He delivered an eloquent speech."),
    ("Frugal", "Careful with money", "He leads a frugal lifestyle."),
    ("Gregarious", "Sociable and outgoing", "She has a gregarious personality."),
    ("Humble", "Not excessively proud", "He remained humble after winning."),
    ("Ingenious", "Clever and inventive", "It was an ingenious solution."),
    ("Jovial", "Cheerful and friendly", "Everyone enjoyed his jovial nature."),
    ("Keen", "Eager or enthusiastic", "She is keen to learn Python."),
    ("Lucid", "Clear and understandable", "He gave a lucid explanation."),
    ("Meticulous", "Very attentive to detail", "Her work was meticulous."),
    ("Nuance", "A subtle difference", "He understood every nuance."),
    ("Obsolete", "No longer in use", "The technology became obsolete."),
    ("Pragmatic", "Focused on practical solutions", "We need a pragmatic approach."),
    ("Quaint", "Attractively old-fashioned", "They visited a quaint village."),
    ("Resilient", "Able to recover quickly", "She remained resilient."),
    ("Serene", "Calm and peaceful", "The lake looked serene."),
    ("Tenacious", "Persistent and determined", "He was a tenacious developer."),
    ("Ubiquitous", "Present everywhere", "Smartphones are ubiquitous."),
    ("Vivid", "Clear and detailed", "She described a vivid dream."),
    ("Wary", "Cautious about danger", "He was wary of strangers."),
    ("Xenial", "Hospitable to guests", "The host was xenial."),
    ("Yearn", "Desire strongly", "They yearn for freedom."),
    ("Zealous", "Highly enthusiastic", "He was a zealous supporter."),
    ("Ambiguous", "Having multiple interpretations", "The instruction was ambiguous."),
    ("Brisk", "Quick and energetic", "They took a brisk walk."),
    ("Coherent", "Logical and consistent", "Her argument was coherent."),
    ("Dauntless", "Fearless and determined", "The explorer was dauntless."),
    ("Empathy", "Understanding others' feelings", "She showed empathy."),
    ("Futile", "Incapable of producing results", "The attempt was futile."),
    ("Gratitude", "Feeling of thankfulness", "He expressed gratitude."),
    ("Harmony", "Agreement or peaceful coexistence", "They lived in harmony."),
    ("Intrepid", "Fearless and adventurous", "She was an intrepid traveller."),
    ("Judicious", "Showing good judgement", "He made a judicious decision."),
    ("Kindle", "Ignite or inspire", "The book kindled his curiosity."),
    ("Lethargic", "Lacking energy", "He felt lethargic."),
    ("Modest", "Not boastful", "She remained modest."),
    ("Nimble", "Quick and light in movement", "The cat was nimble."),
]


def seed_words() -> None:
    conn = get_connection()

    try:
        conn.executemany(
            """
            INSERT INTO words (word, meaning, example)
            VALUES (?, ?, ?)
            ON CONFLICT(word) DO NOTHING
        """,
            WORDS,
        )

        conn.commit()

    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    seed_words()
    print("Vocabulary seeded successfully.")
