from langchain_core.prompts import PromptTemplate
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_community.llms import CTransformers
from langchain.chains import RetrievalQA
import chainlit as cl
import sentence_transformers as t

DB_FAISS_BATH = "vectorstores/db_faiss"

custom_prompt_template = """Use the following pieces of information to answer the user's question.
If you don't know the answer, please just say that you don't know the answer; don't try to make up an answer.

Context: {context}
Question: {question}

Only return the helpful answer below and nothing else.
Helpful answer:
"""
def set_custom_prompt():
    prompt = PromptTemplate(template=custom_prompt_template, input_variables=["context", "question"])
    return prompt

def load_llm():
    llm = CTransformers(
        model="llama-2-7b-chat.ggmlv3.q8_0.bin",
        model_type="llama",
        max_new_tokens=128, 
        temperature=0.3      
    )
    return llm

def retrieval_qa_chain(llm, prompt, db):
    qa_chain = RetrievalQA.from_chain_type(
        llm=llm,
        chain_type="stuff",
        retriever=db.as_retriever(search_kwargs={"k": 1}),#11111 Eaite 2--->1
        return_source_documents=False,         #True--------------------
        chain_type_kwargs={"prompt": prompt, "document_variable_name": "context"}  # Fix added here
    )
    return qa_chain

def qa_bot():
    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        model_kwargs={"device": "cpu"})
    db = FAISS.load_local(DB_FAISS_BATH , embeddings, allow_dangerous_deserialization=True)
    llm = load_llm()
    qa_prompt = set_custom_prompt()
    qa = retrieval_qa_chain(llm, qa_prompt, db)
    return qa

def final_result(query):
    qa_result = qa_bot()
    response = qa_result({"query": query})  
    return response


## Chainlit ####

@cl.on_chat_start
async def start():
    chain = qa_bot()
    msg = cl.Message(content="Starting the bot....")
    await msg.send()
    msg.content = "👋 Hi, welcome to the Medical Bot! How can I assist you today? 🤔"
    await msg.update()
    cl.user_session.set("chain", chain)

@cl.on_message
async def main(message):
    chain = cl.user_session.get("chain")  # Retrieve the chain from the session
    query = message.content  # Extract the message content (the actual query)
        # Handle "thank you" and similar responses
    if query.lower() in ["thank you", "thanks", "thank"]:
        await cl.Message(content="You're welcome! I'm here if you need any further assistance 😊.").send()
        return

    # Pass the query string to the chain
    res = await chain.ainvoke({"query": query})
    answer = res["result"]  # Extract the answer only

    await cl.Message(content=answer).send()  # Send only the answer

