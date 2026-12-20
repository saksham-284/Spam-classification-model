import  streamlit  as st 
import requests
import os
API_URL=os.getenv("API_URL","http://localhost:8000")
st.title("SPAM EMAIL CLASSIFIER")
text=st.text_area("Paste an email or message",height=150)

if st.button("check"):
    try:
        r=requests.post(f"{API_URL}/emails",json={"emails":text},timeout=60)
        if r.status_code==200:
            pred=r.json()["prediction"]
            if pred=="spam email":
                st.error(pred)
            else:
                st.success(pred)
        elif r.status_code==422:
            st.warning(r.json()["detail"][0]["msg"])
        elif r.status_code==429:
            st.warning("too many requests , wait a minute")
        else:
            st.error(f"Error {r.status_code}")
    except requests.exceptions.RequestException:
        st.error("API unreachableor waking up , try again in 30s.")
