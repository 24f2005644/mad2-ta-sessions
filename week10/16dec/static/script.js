// static/script.js — 1. LISTEN with SSE   2. SEND with fetch POST

const app = new Vue({
    el: "#app",

    data: {
        doubt: ""                 // bound to the input box
    },

    mounted() {
        this.loadEventSource()    // start listening when the page loads
    },

    methods: {
        // ---------- 1. LISTEN (SSE) ----------
        loadEventSource() {
            const eventSource = new EventSource("/stream")   // one long-lived connection

            // Must match type='doubt' in sse.publish
            eventSource.addEventListener('doubt', function (event) {
                const data = JSON.parse(event.data)          // text -> JS object

                const board = document.getElementById('doubts')
                const item = document.createElement('div')
                item.textContent = data.doubt
                board.prepend(item)                          // newest doubt on top
            })
        },

        // ---------- 2. SEND (normal POST, not SSE) ----------
        askDoubt() {
            fetch('/ask_doubt', {
                method: 'POST',
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ doubt: this.doubt })  // JS object -> JSON text
            })
                .then(res => res.json())
                .then(data => {
                    if (data.status == "success") {
                        console.log(data.message)
                    }
                    this.doubt = ""                          // clear the input
                })
        }
    }
})
