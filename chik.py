from langchain_community.document_loaders import DirectoryLoader, PyPDFLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_community.vectorstores import FAISS

data_path = "data/"
DB_FAISS_PATH = "vectorstores/db_faiss"


# إنشاء قاعدة بيانات متجهية
def create_vector_db():
    loader = DirectoryLoader(data_path, glob='*.pdf', loader_cls=PyPDFLoader)  
    documents = loader.load()

    text_splitter=RecursiveCharacterTextSplitter(chunk_size=500,chunk_overlap=50)
    texts=text_splitter.split_documents(documents)

        #test documents
    print(f"Number of documents loaded: {len(documents)}")
    print(f"Number of text chunks created: {len(texts)}")

    embeddings=HuggingFaceEmbeddings(
        model_name='sentence-transformers/all-MiniLM-L6-v2',
        model_kwargs= {'device':'cpu'}
    )
    
    db=FAISS.from_documents(texts,embeddings)
    db.save_local(DB_FAISS_PATH)

if __name__=='__main__':  
    create_vector_db()  



