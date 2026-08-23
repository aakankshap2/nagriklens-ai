import streamlit as st
from agent import generate_response


st.set_page_config(
    page_title="NagrikLens AI",
    page_icon="🇮🇳",
    layout="centered"
)


# ---------- Header ----------

st.title("🇮🇳 NagrikLens AI")
st.subheader("Citizen Service & Benefit Navigator")

st.write(
    "Describe your situation and NagrikLens will help you discover "
    "relevant public services, understand potential eligibility, "
    "identify document gaps, and determine your next steps."
)

st.divider()


# ---------- Example questions ----------

st.markdown("### What do you need help with?")

st.caption(
    "Try describing your situation naturally. "
    "For example:"
)

st.info(
    "I am a student from Karnataka and I need financial help for my education."
)


# ---------- User Input ----------

question = st.text_area(
    "Describe your situation",
    placeholder=(
        "Example: I am a student from Karnataka. "
        "What education support might I be eligible for?"
    ),
    height=140
)


# ---------- Analyze ----------

if st.button("Analyze My Situation", type="primary", use_container_width=True):

    if not question.strip():

        st.warning("Please describe your situation first.")

    else:

        with st.spinner("NagrikLens is analyzing your situation..."):

            try:
                response = generate_response(question)

                st.success("Analysis complete")

                st.markdown("## NagrikLens Analysis")

                st.markdown(response)

            except Exception as e:

                st.error(
                    "Something went wrong while analyzing your request."
                )

                st.exception(e)


# ---------- Footer ----------

st.divider()

st.caption(
    "NagrikLens AI provides guidance based on its available knowledge base. "
    "Always verify eligibility, documents, deadlines, and application procedures "
    "with the relevant official government authority."
)