export interface ResearchQuestion {
    id: string;
    question: string;
    question_type: "primary" | "secondary";
}

export interface Criterion {
    id: string;
    description: string;
    is_active: boolean;
}

export interface Protocol {
    research_topic: string;
    research_title: string;
    research_questions: ResearchQuestion[];
    criteria: {
        inclusion: Criterion[];
        exclusion: Criterion[];
    };
}

export interface Artifact {
    id: string;
    document_id: string;
    section: string;
    original_text: string;
    user_text: string;
    status: "draft" | "approved" | "to_compile";
    version: number;
    last_updated?: string;
}
