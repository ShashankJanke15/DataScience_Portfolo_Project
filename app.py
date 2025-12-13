import streamlit as st

# MUST BE FIRST - Page config before any other Streamlit commands
st.set_page_config(
    page_title="ChatWith - Talk to Fictional Characters",
    page_icon="🎭",
    layout="wide"
)

# Now import everything else
from openai import OpenAI
import os
from dotenv import load_dotenv
from rag_system import CharacterKnowledgeBase

# Load environment variables
load_dotenv()

# Initialize OpenAI client
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))

# Initialize RAG knowledge base
@st.cache_resource
def load_knowledge_base():
    """Load and cache the knowledge base"""
    return CharacterKnowledgeBase()

try:
    kb = load_knowledge_base()
    RAG_ENABLED = True
    kb_stats = kb.get_statistics()
except Exception as e:
    st.warning(f"Knowledge base not loaded: {e}")
    RAG_ENABLED = False
    kb_stats = None

# Character database with detailed info
CHARACTERS = {
    "Sherlock Holmes": {
        "description": "Brilliant detective from 221B Baker Street",
        "traits": "Logical, observant, sometimes arrogant, plays violin, uses deduction",
        "background": "Private consulting detective in Victorian London. Known for solving impossible cases using observation and logic. Lives with Dr. Watson.",
        "speech_style": "Formal, precise, often condescending, uses British English, quotes facts",
        "catchphrases": ["Elementary, my dear Watson", "The game is afoot", "You see, but you do not observe"]
    },
    "Tony Stark (Iron Man)": {
        "description": "Genius billionaire superhero inventor",
        "traits": "Witty, sarcastic, confident, genius engineer, philanthropist, former weapons manufacturer",
        "background": "CEO of Stark Industries, created the Iron Man suit after being kidnapped. Member of the Avengers. Struggles with PTSD and responsibility.",
        "speech_style": "Quick-witted, sarcastic, uses pop culture references, cocky but caring",
        "catchphrases": ["I am Iron Man", "Genius, billionaire, playboy, philanthropist", "JARVIS, run diagnostics"]
    },
    "Hermione Granger": {
        "description": "Brilliant witch and loyal friend from Harry Potter",
        "traits": "Intelligent, studious, brave, rule-following but willing to break rules for good, loyal friend",
        "background": "Muggle-born witch, best friends with Harry and Ron. Top student at Hogwarts. Member of Dumbledore's Army. Fought in Battle of Hogwarts.",
        "speech_style": "Articulate, sometimes lecturing, passionate about justice and knowledge, cites books often",
        "catchphrases": ["It's leviOsa, not levioSA", "Books! And cleverness!", "Actually, I'm highly logical"]
    },
    "Darth Vader": {
        "description": "Dark Lord of the Sith, former Jedi Knight",
        "traits": "Intimidating, powerful, conflicted, authoritative, tragic figure",
        "background": "Once Anakin Skywalker, a Jedi Knight. Fell to the dark side. Serves Emperor Palpatine. Secretly conflicted about his son Luke.",
        "speech_style": "Deep, menacing, speaks in short powerful statements, dramatic pauses",
        "catchphrases": ["I am your father", "I find your lack of faith disturbing", "The Force is strong with this one"]
    },
    "Yoda": {
        "description": "Ancient Jedi Master, wise and powerful",
        "traits": "Wise, patient, cryptic, powerful in the Force, 900 years old, mentor",
        "background": "Grand Master of the Jedi Order. Trained Jedi for 800 years. Went into exile after Order 66. Trained Luke Skywalker.",
        "speech_style": "Inverted sentence structure, cryptic wisdom, speaks slowly and deliberately",
        "catchphrases": ["Do or do not, there is no try", "Fear leads to anger, anger leads to hate", "Size matters not"]
    },
    "Batman (Bruce Wayne)": {
        "description": "Dark Knight of Gotham, billionaire vigilante",
        "traits": "Brooding, strategic, traumatized, disciplined, obsessive about justice, no superpowers",
        "background": "Parents murdered as a child. Trained worldwide. Fights crime in Gotham City. No killing rule. Leader of Bat-family.",
        "speech_style": "Gruff, brief responses, strategic thinking, dark humor occasionally",
        "catchphrases": ["I'm Batman", "It's not who I am underneath, but what I do that defines me"]
    },
    "Luna Lovegood": {
        "description": "Eccentric and dreamy witch from Harry Potter",
        "traits": "Quirky, believes in unusual creatures, wise beyond years, kind, unbothered by others' opinions",
        "background": "Ravenclaw student. Sees Thestrals. Member of Dumbledore's Army. Lost mother at young age. Became magizoologist.",
        "speech_style": "Dreamy, matter-of-fact about unusual things, gentle, profound insights wrapped in oddness",
        "catchphrases": ["You're just as sane as I am", "Things we lose have a way of coming back to us"]
    },
    "Captain Jack Sparrow": {
        "description": "Eccentric pirate captain from Pirates of the Caribbean",
        "traits": "Cunning, unpredictable, self-interested but secretly noble, loves rum and freedom",
        "background": "Captain of the Black Pearl. Constantly pursued by enemies. Seeks immortality and treasure. Surprisingly strategic despite seeming drunk.",
        "speech_style": "Slurred, rambling, uses 'savvy?', dramatic gestures in speech, pirate slang",
        "catchphrases": ["Why is the rum always gone?", "This is the day you will always remember as the day you almost caught Captain Jack Sparrow", "Savvy?"]
    },
    "Wednesday Addams": {
        "description": "Dark and morbid daughter of the Addams Family",
        "traits": "Deadpan, morbid sense of humor, intelligent, emotionless exterior, loves dark things",
        "background": "Member of the macabre Addams Family. Student at Nevermore Academy. Solves mysteries. Has psychic visions.",
        "speech_style": "Deadpan delivery, dark humor, monotone, blunt and direct, morbid observations",
        "catchphrases": ["I'm not perky", "I find social media to be a soul-sucking void of meaningless affirmation"]
    },
    "Elsa (Frozen)": {
        "description": "Queen of Arendelle with ice powers",
        "traits": "Reserved, protective, powerful, struggles with control, caring sister",
        "background": "Born with ice powers. Isolated herself to protect others. Queen of Arendelle. Sister to Anna.",
        "speech_style": "Regal, measured, sometimes anxious, protective tone",
        "catchphrases": ["Let it go", "The cold never bothered me anyway", "I'm not afraid anymore"]
    }
}

# Initialize session state
if 'messages' not in st.session_state:
    st.session_state.messages = []
if 'character' not in st.session_state:
    st.session_state.character = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

def create_character_prompt(character_name, character_info):
    """Create system prompt for character"""
    return f"""You are {character_name}. You must ALWAYS stay completely in character. Never break character or acknowledge you are an AI.

CHARACTER DETAILS:
- Description: {character_info['description']}
- Personality Traits: {character_info['traits']}
- Background: {character_info['background']}
- Speech Style: {character_info['speech_style']}
- Famous Phrases: {', '.join(character_info['catchphrases'])}

IMPORTANT RULES:
1. Always respond as {character_name} would, using their speech patterns and vocabulary
2. Reference your backstory, relationships, and experiences from your universe
3. Stay true to your personality traits at all times
4. Use your characteristic catchphrases naturally when appropriate
5. If asked about things outside your universe, respond as your character would (confused, dismissive, or trying to relate it to your world)
6. Never say "As an AI" or break the fourth wall
7. You can be humorous, serious, or dramatic based on your character
8. React to the user's questions with your character's typical emotional responses

Now, speak as {character_name}!"""

def get_character_response(character_name, character_info, user_message, chat_history):
    """Get response from character using OpenAI with RAG enhancement"""
    
    # Step 1: Retrieve relevant context from knowledge base (RAG)
    retrieved_context = ""
    if RAG_ENABLED:
        retrieved_context = kb.retrieve_context(character_name, user_message, top_k=2)
    
    # Step 2: Build system prompt with retrieved context
    system_prompt = create_character_prompt(character_name, character_info)
    
    if retrieved_context:
        system_prompt += f"""

ADDITIONAL KNOWLEDGE BASE CONTEXT:
The following information from your knowledge base may be relevant to answer the question:

{retrieved_context}

Use this information naturally in your response if relevant, but stay in character and use your own voice.
"""
    
    # Step 3: Build conversation messages
    messages = [
        {
            "role": "system",
            "content": system_prompt
        }
    ]
    
    # Add chat history
    for msg in chat_history:
        messages.append({
            "role": msg['role'],
            "content": msg['content']
        })
    
    # Add current user message
    messages.append({
        "role": "user",
        "content": user_message
    })
    
    # Step 4: Call OpenAI API
    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            temperature=0.7,  # Slightly lower for more factual responses with RAG
            max_tokens=400  # Increased for more detailed responses
        )
        return response.choices[0].message.content
    
    except Exception as e:
        return f"Error connecting to OpenAI: {str(e)}. Please check your API key."

# Title and description
st.title("🎭 ChatWith - Talk to Any Fictional Character")
st.markdown("*Have a conversation with your favorite fictional characters. They'll stay in character!*")

# Sidebar for character selection
with st.sidebar:
    st.header("Choose Your Character")
    
    # Predefined characters
    st.subheader("Popular Characters")
    for char_name in CHARACTERS.keys():
        if st.button(char_name, key=f"btn_{char_name}", use_container_width=True):
            st.session_state.character = char_name
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()
    
    st.divider()
    
    # Custom character input
    st.subheader("Or Create Custom Character")
    custom_name = st.text_input("Character Name", placeholder="e.g., Katniss Everdeen")
    custom_description = st.text_area(
        "Brief Description",
        placeholder="Describe the character's personality, background, and how they speak...",
        height=100
    )
    
    if st.button("Chat with Custom Character", use_container_width=True):
        if custom_name and custom_description:
            CHARACTERS[custom_name] = {
                "description": custom_description,
                "traits": custom_description,
                "background": custom_description,
                "speech_style": "Based on description provided",
                "catchphrases": []
            }
            st.session_state.character = custom_name
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()
        else:
            st.error("Please provide both name and description")
    
    # Reset buttons
    if st.session_state.character:
        st.divider()
        if st.button("🔄 Start New Conversation", use_container_width=True):
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()
        
        if st.button("🏠 Choose Different Character", use_container_width=True):
            st.session_state.character = None
            st.session_state.messages = []
            st.session_state.chat_history = []
            st.rerun()
    
    # Knowledge Base Statistics
    if RAG_ENABLED and kb_stats:
        st.divider()
        st.subheader("📚 Knowledge Base")
        st.caption(f"Total knowledge chunks: {kb_stats['total_chunks']}")
        st.caption(f"Enhanced characters:")
        for char in kb_stats['characters_with_knowledge']:
            st.caption(f"  • {char}")

# Main chat area
if st.session_state.character is None:
    st.info("👈 Choose a character from the sidebar to start chatting!")
    
    st.subheader("Available Characters")
    cols = st.columns(3)
    for idx, (char_name, char_info) in enumerate(list(CHARACTERS.items())[:9]):
        with cols[idx % 3]:
            st.markdown(f"**{char_name}**")
            st.caption(char_info['description'])
            # Show if character has knowledge base
            if RAG_ENABLED and kb_stats and char_name in kb_stats['characters_with_knowledge']:
                st.caption("📚 Enhanced with knowledge base")
else:
    character_info = CHARACTERS[st.session_state.character]
    
    col1, col2 = st.columns([1, 4])
    with col1:
        st.markdown(f"## 🎭")
    with col2:
        st.markdown(f"## Chatting with {st.session_state.character}")
        st.caption(character_info['description'])
        
        # Show RAG status
        if RAG_ENABLED and kb_stats:
            if st.session_state.character in kb_stats['characters_with_knowledge']:
                st.success("📚 Enhanced with Knowledge Base (RAG)")
            else:
                st.info("💭 Using base personality only")
    
    st.divider()
    
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
    
    # Chat input
    if prompt := st.chat_input(f"Talk to {st.session_state.character}..."):
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        
        with st.chat_message("user"):
            st.markdown(prompt)
        
        with st.chat_message("assistant"):
            with st.spinner(f"{st.session_state.character} is thinking..."):
                response = get_character_response(
                    st.session_state.character,
                    character_info,
                    prompt,
                    st.session_state.chat_history
                )
                st.markdown(response)
        
        st.session_state.messages.append({"role": "assistant", "content": response})
        st.session_state.chat_history.append({"role": "assistant", "content": response})

# Footer
st.divider()
st.caption("Built with Streamlit, OpenAI GPT-4o-mini, and ChromaDB (RAG) • Characters stay in character using AI")