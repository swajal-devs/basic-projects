const upload_btn=document.body.querySelector("#upload-btn")
const fileinp=document.body.querySelector("#file-input")
const filen_area=document.body.querySelector("#file-name")
var validfile=false
let form_data=null
let file=null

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
                console.log("UPLAOD")
            }
            else{
                upload_btn.textContent="Failed To Upload"
            }}
        catch(error){
            upload_btn.textContent="Server Error !"
        }
        
    }
    else{
        upload_btn.textContent="Upload PDF File !"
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