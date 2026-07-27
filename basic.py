import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

st.write('hello world')


# directly creates table

df=pd.DataFrame({
    'first column':['a','b','c'],
    'second column':['d','e','f']
})
df

x=10
'x','madldlj',x
'x','madldlj',x

arr=np.random.normal(1,1,size=100)
fig,ax=plt.subplots()
ax.hist(arr,bins=20)
fig

st.markdown('Hello ***world***')
st.markdown('**Hello** world')

st.title('This is Streamlit framework')
st.header('This is Streamlit Framework')
st.subheader('This is Streamlit Framework')
st.write('This is Streamlit Framework ')
st.write(pd.DataFrame(np.random.randn(10,10)))
st.table(pd.DataFrame(np.random.randn(10,10)))
st.dataframe(np.random.randn(10,10))
st.write('This is Streamlit Framework ')

dataframe = pd.DataFrame(
    np.random.randn(10, 20),
    columns=['col %d' % i for i in range(20)])

st.dataframe(dataframe.style.highlight_max(axis=1))
st.line_chart(plt.plot(dataframe))
map_data=pd.DataFrame(
    np.random.randn(1000,2)/[50,50] + [37.76,-122.4],
    columns=['lat','lon']
)
st.map(map_data)