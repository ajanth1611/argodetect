function predictDisease(){

let file = document.getElementById("imageUpload").files[0];

let formData = new FormData();
formData.append("image", file);

fetch("http://127.0.0.1:5000/predict",{
method:"POST",
body:formData
})
.then(res => res.json())
.then(data => {

document.getElementById("result").innerHTML =
`
<h2>Disease : ${data.disease}</h2>
<h3>Confidence : ${data.confidence}%</h3>
<p><b>Treatment:</b> ${data.treatment}</p>
<p><b>Prevention:</b> ${data.prevention}</p>
`;

})

}