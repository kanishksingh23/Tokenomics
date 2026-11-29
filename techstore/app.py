"""Streamlit demo for the TechStore support agent.

    streamlit run app.py

The right-hand inspector is the important half: for each answer it shows what happened
underneath (FAQ shortcut or model, routing tier and escalation, documents sent, tokens, cost,
latency, provider cache hits, memory) and which cost techniques are switched on. The demo
walkthrough is docs/demo_script.md.
"""
from __future__ import annotations

import uuid

import streamlit as st

import config
from agent import SupportAgent
from tokenomics import tracing
from tokenomics.pricing import pricing_status

st.set_page_config(page_title="TechStore Support", page_icon="🎧", layout="wide")

PRESETS = [
    "Can I return opened headphones?",
    "Where is my order #48213?",
    "I was charged for order 48712 three times. Where is my money?",
    "X200 or Y500 for a noisy office?",
]


@st.cache_resource
def get_agent(model: str, retriever: str, top_k: int, mock: bool, memory: str) -> SupportAgent:
    # Full history (memory off) uses the cache-friendly layout; trimming needs classic.
    layout = config.CHAT_LAYOUT if memory == "off" else "classic"
    return SupportAgent(model=model, retriever_mode=retriever, top_k=top_k, mock=mock,
                        memory=memory, layout=layout)


if "history" not in st.session_state:
    st.session_state.history = []
    st.session_state.spend = 0.0

# ---------------------------------------------------------------- sidebar
with st.sidebar:
    st.subheader("Try these")
    for i, preset in enumerate(PRESETS):
        if st.button(preset, use_container_width=True, key=f"preset_{i}"):
            st.session_state.pending = preset

    st.divider()
    st.subheader("⚙️ Configuration")
    model_options = ["auto", config.FRONTIER_MODEL, config.ECONOMY_MODEL]
    model = st.selectbox("Model", model_options,
                         index=model_options.index(config.DEFAULT_MODEL)
                         if config.DEFAULT_MODEL in model_options else 0,
                         help="auto: the cheap model answers first; the expensive one is asked only "
                              "if that answer looks weak (model routing).")
    retriever_modes = ["auto", "keyword", "embedding"]
    def_idx = retriever_modes.index(config.RETRIEVER) if config.RETRIEVER in retriever_modes else 0
    retriever = st.selectbox("Retriever", retriever_modes, index=def_idx,
                             help="keyword: BM25, no dependencies. embedding: MiniLM on CPU. "
                                  "auto: embedding if installed, else keyword.")
    top_k = st.slider("Documents retrieved", 1, 6, config.TOP_K)
    memory = st.selectbox("Conversation memory", ["off", "facts", "window", "summary"],
                          help="off (default): every earlier turn resent word for word, in the "
                               "cache-friendly layout the provider bills cheaply. Or trim: keep "
                               "the last 2 exchanges and turn older ones into a facts note "
                               "(facts), drop them (window), or summarise them (summary).")
    mock = st.toggle("Mock mode (no API key, no spend)", value=not bool(config.API_KEY))
    if mock:
        st.caption("⚠️ Stub model. Retrieval and cost accounting are real; the answer text is not.")
    elif not config.API_KEY:
        st.error("No OPENAI_API_KEY set. Enable mock mode or add a key to .env")

    if st.session_state.history and st.button("New conversation", use_container_width=True):
        st.session_state.history = []
        st.session_state.spend = 0.0
        st.session_state.chat_no = st.session_state.get("chat_no", 0) + 1   # a new chat id
        st.rerun()

    st.divider()
    st.caption(f"Endpoint `{config.BASE_URL}`")
    st.caption(f"Pricing as of {config.PRICING_AS_OF}")
    _price_level, _price_msg = pricing_status()
    if _price_level != "ok":
        st.warning(_price_msg)

agent = get_agent(model, retriever, top_k, mock, memory)

# chat_input must be called at the top level, not inside a column, or Streamlit
# renders it inline instead of pinning it to the bottom of the viewport.
typed = st.chat_input("Ask about orders, returns, products, billing...")
question = typed or st.session_state.pop("pending", None)

if question:
    with st.spinner("Thinking..."):
        # One Langfuse session per browser session groups this visitor's traces.
        sid = st.session_state.setdefault("trace_session", f"ui-{uuid.uuid4().hex[:8]}")
        # The conversation so far, so follow-ups ("and the other one?") make sense.
        history = []
        for turn in st.session_state.history:
            # Cache layout: resend each message exactly as it was sent (documents included),
            # so the prompt starts the same way every turn and the provider can reuse it.
            sent = (turn.sent_user_message if getattr(turn, "prompt_layout", "") == "cache"
                    and turn.sent_user_message else turn.question)
            history += [{"role": "user", "content": sent},
                        {"role": "assistant", "content": turn.error or turn.answer}]
        # Each browser session is one client with its own daily budget (spending limits).
        result = agent.ask(question, session_id=f"{sid}-c{st.session_state.get('chat_no', 0)}",
                           history=history, client_id=sid)
    st.session_state.history.append(result)
    st.session_state.spend += result.cost_usd

# ---------------------------------------------------------------- layout
left, right = st.columns([3, 2], gap="large")

with left:
    st.title("🎧 TechStore Support")
    st.caption("Model **auto** routes each question: cheap model first, the expensive one only when needed.")

    if not st.session_state.history:
        st.info("Ask a question below, or pick one from the sidebar.")
    for turn in st.session_state.history:
        with st.chat_message("user"):
            st.write(turn.question)
        with st.chat_message("assistant"):
            st.write(turn.error or turn.answer)

with right:
    st.subheader("🔍 Inspector")
    if not st.session_state.history:
        st.caption("Shows what happened underneath each answer.")
    else:
        r = st.session_state.history[-1]
        titles = {d.id: d.title for d in agent.docs}

        st.caption(f"Latest turn · *{r.question[:60]}{'...' if len(r.question) > 60 else ''}*")

        a, b = st.columns(2)
        if r.cost_is_estimate:
            a.metric("Est. cost", f"~${r.cost_usd:.6f}",
                     help=f"Estimate. Prompt tokens counted locally; output assumed to be "
                          f"{config.MOCK_OUTPUT_TOKENS} tokens. A real answer may be longer, "
                          "and output costs 5x input on Sol.")
        else:
            a.metric("Cost", f"${r.cost_usd:.6f}",
                     help="From provider-reported token counts x the price table in tokenomics/pricing.py.")
        b.metric("Latency", "—" if r.cost_is_estimate else f"{r.latency_ms:.0f} ms")
        a.metric("Prompt tokens", r.prompt_tokens)
        b.metric("Output tokens (assumed)" if r.cost_is_estimate else "Output tokens",
                 r.completion_tokens)
        if r.cached_prompt_tokens:
            st.caption(f"{r.cached_prompt_tokens} prompt tokens served from provider cache "
                       "(billed at the cheaper cached rate)")

        st.divider()
        st.caption(f"**Retrieved documents** · top {len(r.retrieved)} of {len(agent.docs)}")
        for doc_id in r.retrieved:
            st.markdown(f"**{titles.get(doc_id, doc_id)}**  \n`{doc_id}`")
        if r.orders_used:
            st.caption("**Order records injected**")
            for o in r.orders_used:
                st.markdown(f"`#{o}`")
        st.caption(f"Retrieval {r.retrieval_ms:.2f} ms via **{r.retriever}** · `{r.model}`")
        if r.served_by == "limit":
            st.caption(f"⛔ Spending limit: {r.limit_reason}. No model was called.")
        elif r.served_by != "model":
            st.caption(f"⚡ Answered by the **{r.served_by}** with no model call "
                       f"({r.faq_id or r.cache_kind}).")
        elif r.limit_action == "downgrade":
            st.caption(f"↘️ Downgraded to `{r.model}`: {r.limit_reason}.")
        if r.route_tier:
            if r.escalated:
                st.caption(f"🔀 Routing: `{r.first_model}` answered first, but the answer looked weak "
                           f"(uncertainty {r.route_uncertainty:.2f}: {', '.join(r.route_signals or {})}), "
                           f"so `{r.model}` was asked. Both calls are in the cost.")
                with st.expander("Discarded cheap answer"):
                    st.write(r.first_answer)
            else:
                st.caption(f"🔀 Routing: **{r.route_tier}** model `{r.model}` ({r.route_reason})"
                           + (f" · not escalated: {r.route_suppressed}" if r.route_suppressed else ""))
        if r.turn > 1:
            st.caption(f"Turn {r.turn} · memory **{r.memory_mode}**"
                       + (f" · {r.memory_dropped_turns} earlier turn(s) shrunk"
                          if r.memory_dropped_turns else " · full history sent"))
        url = tracing.trace_url(r.trace_id)
        if url:
            st.markdown(f"[View this trace in Langfuse ↗]({url})")

        st.divider()
        est = any(t.cost_is_estimate for t in st.session_state.history)
        st.metric("Est. session spend" if est else "Session spend",
                  f"{'~' if est else ''}${st.session_state.spend:.5f}",
                  help="What this conversation has cost so far, every model call included.")
        st.caption(f"{len(st.session_state.history)} question(s) this session")

        st.divider()
        on = [("short instructions", agent.system_prompt_name == "system_prompt.txt"),
              ("verbosity=low", agent.verbosity == "low"),
              ("adaptive context", agent.context_margin is not None),
              ("FAQ shortcut", agent.faq is not None),
              ("routing", agent.router is not None),
              ("prompt-cache layout", agent.prompt_layout == "cache"),
              (f"memory: {agent.memory_mode}", agent.memory_mode != "off"),
              ("spending limits", agent.limits is not None)]
        st.caption("**Techniques on:** " + " · ".join(f"✅ {n}" for n, ok in on if ok)
                   + "".join(f" · ⬜ {n}" for n, ok in on if not ok and not n.startswith("memory")))
