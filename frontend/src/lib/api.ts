const API_URL = "http://localhost:8000";

export type FlashcardFront = {
    text: string;
    hint?: string;
};

export type Example = {
    sentence: string;
    translation: string;
};

export type FlashcardBack = {
    answer: string;
    base_form: string;
    explanation: string;
    examples: Example[];
};

export type Flashcard = {
    id: string;
    type: string;
    front: FlashcardFront;
    back: FlashcardBack;
    metadata: Record<string, any>;
};

export type Feedback = {
    is_correct: boolean;
    score: number;
    feedback_text: string;
    correction?: string;
};

export async function ingestText(text: string): Promise<{ status: string; chunks_added: number }> {
    try {
        const res = await fetch(`${API_URL}/ingest`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ text }),
        });
        if (!res.ok) throw new Error("Failed to ingest text");
        return res.json();
    } catch (error) {
        console.error(error);
        throw error;
    }
}

export async function generateCard(targetWord: string): Promise<Flashcard> {
    try {
        const res = await fetch(`${API_URL}/card/generate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ target_word: targetWord }),
        });
        if (!res.ok) throw new Error("Failed to generate card");
        return res.json();
    } catch (error) {
        console.error(error);
        throw error;
    }
}

export async function evaluateAnswer(card: Flashcard, userInput: string): Promise<Feedback> {
    try {
        const res = await fetch(`${API_URL}/card/evaluate`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                answer: { card_id: card.id, user_input: userInput },
                card: card
            }),
        });
        if (!res.ok) throw new Error("Failed to evaluate answer");
        return res.json();
    } catch (error) {
        console.error(error);
        throw error;
    }
}
