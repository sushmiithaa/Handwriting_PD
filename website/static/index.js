let canvas
let context
let paint
let clickX = []
let clickY = []
let clickDrag = []



function startCanvas() {
    canvas = document.getElementById("canvas")
    context = canvas.getContext("2d")
    // image = document.getElementById("img")
    // context.drawImage(image, 0, 0, 224, 224); 
    var background = new Image();
    background.src = "static/images/spiral5.jpg"
    background.onload = function(){
        context.drawImage(background,0,0,canvas.width,canvas.height);   
    }
    // context.globalCompositeOperation = "copy";

    context.strokeStyle = "#000000"
    context.lineJoin = "round"
    context.lineWidth = 5

    canvas.addEventListener("touchstart", function (e) {
        var touch = e.touches[0]
        var mouseEvent = new MouseEvent("mousedown", {
            clientX: touch.clientX,
            clientY: touch.clientY,
        })
        canvas.dispatchEvent(mouseEvent)
    })

    canvas.addEventListener("touchmove", function (e) {
    var touch = e.touches[0]
    var mouseEvent = new MouseEvent("mousemove", {
    clientX: touch.clientX,
    clientY: touch.clientY,
    })
    canvas.dispatchEvent(mouseEvent)
    })

    canvas.addEventListener("touchend", function (e) {
    var mouseEvent = new MouseEvent("mouseup")
    canvas.dispatchEvent(mouseEvent)
    })

    // checking if there has been a mouse activity
    $('#canvas').mousedown(function (e) {
    paint = true
    addClick(e.pageX - this.offsetLeft, e.pageY - this.offsetTop, false)
    drawCanvas()
    })
    // checking if there has been a mouse activity
    $('#canvas').mousemove(function (e) {
    if (paint) {
    addClick(e.pageX - this.offsetLeft, e.pageY - this.offsetTop, true)
    drawCanvas()
    }
    })

    $('#canvas').mouseup(function (e) {
    paint = false
    drawCanvas()
    })

    $('#canvas').mouseleave(function (e) {
    paint = false
    })
}

function addClick(x, y, dragging) {
    clickX.push(x)
    clickY.push(y)
    clickDrag.push(dragging)
}

function clearCanvas() {
    context.clearRect(0, 0, canvas.width, canvas.height)
    var background = new Image();
    background.src = "static/images/spiral5.jpg"
    background.onload = function(){
        context.drawImage(background,0,0,canvas.width,canvas.height);   
    }
}
function resetCanvas() {
    clickX = []
    clickY = []
    clickDrag = []
    clearCanvas()
}

function drawCanvas() {
    for(let i=0; i<clickX.length; i++) {
        context.beginPath()
        if (clickDrag[i] && i) {
            context.moveTo(clickX[i - 1], clickY[i - 1])
        } 
        else {
            context.moveTo(clickX[i] - 1, clickY[i])
        }
        context.lineTo(clickX[i], clickY[i])
        context.closePath()
        context.stroke()
    }
}