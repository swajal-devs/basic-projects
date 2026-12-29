const upload_btn=document.body.querySelector("#upload-btn")
const fileinp=document.body.querySelector("#file-input")
const filen_area=document.body.querySelector("#file-name")
const docarea=document.body.querySelector("#document-list")
var validfile=false
let form_data=null
let file=null

async function get_docs(){
    const response=await fetch("http://127.0.0.1:8000/documents/get",{
        method:"GET",
    })
    const record=await response.json();
    text=""
    record.records.forEach((element)=>{
        id=element.id
        filename=element.filename
        time=element.uploadtime
        text+=`<div class="doc-container"><div>ID : ${id}</div><div>FILE NAME : ${filename}</div><div>UPLOAD TIME : ${time[1]}</div></div>`
    })
    docarea.innerHTML=text
}
document.addEventListener("DOMContentLoaded", () => {
    get_docs();
});
upload_btn.addEventListener("click",async function uploadpdf(event){
    event.preventDefault()
    if(validfile){
        upload_btn.textContent="Uploading..."
        try{
            const response=await fetch("http://127.0.0.1:8000/upload",{
                method:"POST",
                body:form_data
            })
            if (response.ok){
                upload_btn.textContent="Uploaded SuccessFully !"
                console.log("UPLOADED")
                fileinp.value=""
                form_data=null
                validfile=false
                filen_area.textContent="NO FILE SELECTED"
                setTimeout(()=>{
                    upload_btn.textContent="Upload"
                },2000)
                window.location.reload()
            }
            else{
                upload_btn.textContent="Failed To Upload"
            }}
        catch(error){
            upload_btn.textContent="Server Error !"
        }
        
    }
    else{
        upload_btn.textContent="Choose PDF File !"
        setTimeout(()=>{
                    upload_btn.textContent="Upload"
                },2000)
    }
    
})
fileinp.addEventListener("change",()=>{
    file=fileinp.files[0]
    if (!file){
        filen_area.innerHTML="NO FILE SELECTED"
    }
    else if (file.type=="application/pdf"){
        const filesize=fileinp.files[0].size
        if ((filesize/1024)>=1024){
            text=` <div>SELETCED FILE : ${file.name}</div><div> FILE SIZE : ${(filesize/(1024*1024)).toFixed(2)} MB `
        }
        else{
            text=` <div>SELETCED FILE : ${file.name}</div><div> FILE SIZE : ${(filesize/1024).toFixed(2)} KB `
        }
        validfile=true
        form_data=new FormData()
        form_data.append("file",file)
        filen_area.innerHTML=text
    }
    else{
        validfile=false
        fileinp.value=""
        filen_area.textContent="PDF FILES ONLY !"
    }
})