const API = window.TECHINTEL_API_URL || "http://127.0.0.1:8000";

let documents = [];

// ==========================================
// NAVIGATION
// ==========================================

function showSection(section) {
    document.querySelectorAll(".page").forEach(page => {
        page.classList.remove("active");
    });

    document.querySelectorAll(".nav-item[data-section]").forEach(button => {
        button.classList.remove("active");
    });

    const page = document.getElementById(section);

    if (!page) return;

    page.classList.add("active");

    const navButton = document.querySelector(
        `[data-section="${section}"]`
    );

    if (navButton) {
        navButton.classList.add("active");
    }

    const titles = {
        dashboard: "Dashboard",
        documents: "Documents",
        chat: "Research Assistant",
        comparison: "Compare Documents",
        graph: "Knowledge Graph"
    };

    document.getElementById("page-title").textContent =
        titles[section] || section;

    if (["documents", "comparison", "dashboard"].includes(section)) {
        loadDocuments();
    }
}

document.querySelectorAll(".nav-item[data-section]").forEach(button => {
    button.addEventListener("click", () => {
        showSection(button.dataset.section);
    });
});


// ==========================================
// HTML ESCAPING
// ==========================================

function escapeHTML(value) {
    return String(value ?? "").replace(/[&<>"']/g, char => ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        '"': "&quot;",
        "'": "&#39;"
    }[char]));
}

// ==========================================
// MARKDOWN RENDERING
// ==========================================

function renderMarkdown(content) {
    if (typeof marked === "undefined" || typeof DOMPurify === "undefined") {
        return escapeHTML(content);
    }

    const html = marked.parse(String(content ?? ""), {
        gfm: true,
        breaks: true
    });

    return DOMPurify.sanitize(html);
}

// ==========================================
// DOCUMENT DISPLAY
// ==========================================

function documentRow(doc, library = false) {
    const name = escapeHTML(
        doc.original_filename || doc.filename || "Untitled PDF"
    );

    const pages = Number(doc.total_pages) || 0;

    return `
        <div class="document-item">

            <div class="doc-name">
                <span class="pdf-icon">PDF</span>

                <span>
                    <strong>${name}</strong>
                    <small>PDF document</small>
                </span>
            </div>

            <span class="file-type">PDF</span>

            <span class="doc-meta">
                ${pages} pages
            </span>

            <span class="${library ? "doc-id" : "doc-meta"}">
                ${library
                    ? escapeHTML((doc.document_id || "").slice(0, 18))
                    : "In library"}
            </span>

            <button
                class="doc-open"
                title="Open research assistant"
                onclick="showSection('chat')">
                ›
            </button>

        </div>
    `;
}


// ==========================================
// LOAD DOCUMENTS
// ==========================================

async function loadDocuments() {
    const list = document.getElementById("document-list");

    try {
        const response = await fetch(`${API}/documents`);

        if (!response.ok) {
            throw new Error("Could not load documents");
        }

        documents = await response.json();

        // Update dashboard document count
        document.getElementById("document-count").textContent =
            documents.length;

        document.getElementById("library-count").textContent =
            `${documents.length} document${documents.length === 1 ? "" : "s"} in your library`;

        // Update document library
        list.innerHTML = documents.length
            ? documents.map(doc => documentRow(doc, true)).join("")
            : `
                <div class="empty-inline">
                    No documents yet. Upload a PDF to get started.
                </div>
            `;

        // Update dashboard recent documents
        const dash = document.getElementById(
            "dashboard-document-list"
        );

        dash.innerHTML = documents.length
            ? documents.slice(0, 5).map(doc => documentRow(doc, false)).join("")
            : `
                <div class="empty-inline">
                    Your recently accessed papers will appear here.
                    Upload a PDF to get started.
                </div>
            `;

        populateDocumentSelectors();
        filterDocuments();

    } catch (error) {
        list.innerHTML = `
            <div class="empty-inline">
                ${escapeHTML(error.message)}.
                Check that the TechIntel API is running.
            </div>
        `;
    }
}


// ==========================================
// DOCUMENT SEARCH
// ==========================================

function filterDocuments() {
    const query = (
        document.getElementById("document-search")?.value || ""
    ).toLowerCase();

    const filtered = documents.filter(doc =>
        (doc.original_filename || doc.filename || "")
            .toLowerCase()
            .includes(query)
    );

    const list = document.getElementById("document-list");

    if (list) {
        list.innerHTML = filtered.length
            ? filtered.map(doc => documentRow(doc, true)).join("")
            : `
                <div class="empty-inline">
                    No matching documents found.
                </div>
            `;
    }
}


// ==========================================
// DOCUMENT SELECTORS
// ==========================================

function populateDocumentSelectors() {
    ["document-a", "document-b"].forEach(id => {
        const select = document.getElementById(id);

        const previous = select.value;

        select.innerHTML = `
            <option value="">Select a document</option>
        `;

        documents.forEach(doc => {
            const option = document.createElement("option");

            option.value = doc.document_id;

            option.textContent =
                doc.original_filename || doc.filename;

            select.appendChild(option);
        });

        if (documents.some(doc => doc.document_id === previous)) {
            select.value = previous;
        }
    });
}


// ==========================================
// UPLOAD PDF
// ==========================================

async function uploadPDF() {
    const input = document.getElementById("pdf-file");

    const status = document.getElementById("upload-status");

    if (!input.files.length) {
        status.textContent = "Please choose a PDF first.";
        return;
    }

    const file = input.files[0];

    if (!file.name.toLowerCase().endsWith(".pdf")) {
        status.textContent = "Please choose a PDF file.";
        return;
    }

    const formData = new FormData();

    formData.append("file", file);

    status.textContent = "Uploading and processing PDF…";

    try {
        const response = await fetch(`${API}/upload`, {
            method: "POST",
            body: formData
        });

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Upload failed");
        }

        status.textContent =
            `Added ${result.original_filename || file.name} to your library.`;

        input.value = "";

        await loadDocuments();

    } catch (error) {
        status.textContent = `Upload failed: ${error.message}`;
    }
}


// Automatically upload when a PDF is selected
document.getElementById("pdf-file").addEventListener(
    "change",
    uploadPDF
);


// ==========================================
// AI RESEARCH ASSISTANT
// ==========================================

async function askQuestion() {
    const input = document.getElementById("question");

    const question = input.value.trim();

    const output = document.getElementById("chat-results");

    if (!question) {
        output.innerHTML = `
            <p>Please enter a question to get started.</p>
        `;
        return;
    }

    output.innerHTML = `
        <p>Searching your documents and preparing an answer…</p>
    `;

    try {
        const response = await fetch(
            `${API}/ask?question=${encodeURIComponent(question)}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Question failed");
        }

        const sources = (result.sources || []).map(source => `
            <div class="document-item">

                <strong>
                    ${escapeHTML(source.filename)}
                </strong>

                <p>
                    Page ${escapeHTML(source.page)}
                    · Relevance ${escapeHTML(source.relevance_score)}
                </p>

                <p>
                    ${escapeHTML(source.supporting_text)}
                </p>

            </div>
        `).join("");

        output.innerHTML = `
            <h3>Answer</h3>

<div class="answer-content">
    ${renderMarkdown(result.answer)}
</div>

<h3>Supporting evidence</h3>

            ${sources || "<p>No supporting passages were returned.</p>"}

        `;

        input.value = "";

    } catch (error) {
        output.innerHTML = `
            <p>Unable to answer: ${escapeHTML(error.message)}</p>
        `;
    }
}


// ==========================================
// COMPARE DOCUMENTS
// ==========================================

async function compareDocuments() {
    const idA = document.getElementById("document-a").value;

    const idB = document.getElementById("document-b").value;

    const output = document.getElementById("comparison-result");

    if (!idA || !idB) {
        output.innerHTML = `
            <div class="comparison-empty">
                <h3>Select two documents</h3>
                <p>Choose a paper in each field to begin.</p>
            </div>
        `;
        return;
    }

    if (idA === idB) {
        output.innerHTML = `
            <div class="comparison-empty">
                <h3>Choose two different documents</h3>
                <p>A paper cannot be compared with itself.</p>
            </div>
        `;
        return;
    }

    output.innerHTML = `
        <div class="comparison-empty">
            <p>Reading both documents and preparing the comparison…</p>
        </div>
    `;

    try {
        const params = new URLSearchParams({
            document_id_a: idA,
            document_id_b: idB
        });

        const response = await fetch(
            `${API}/compare?${params}`
        );

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Comparison failed");
        }

        output.innerHTML = `

    <div class="surface comparison-result-card">

        <div class="eyebrow">
            DOCUMENT COMPARISON
        </div>

        <h2 class="comparison-title">
            ${escapeHTML(result.document_a || "Document A")}

            <span>vs.</span>

            ${escapeHTML(result.document_b || "Document B")}
        </h2>

        <div class="comparison-grid">
            ${renderComparisonResult(result.comparison)}
        </div>

    </div>

`;

    } catch (error) {
        output.innerHTML = `
            <div class="comparison-empty">
                <p>Comparison failed: ${escapeHTML(error.message)}</p>
            </div>
        `;
    }
}function renderComparisonSection(title, content) {
    if (
        content === undefined ||
        content === null ||
        content === ""
    ) {
        return "";
    }

    let formattedContent = "";

    if (Array.isArray(content)) {
        const items = content
            .map(item => {
                const value = typeof item === "object"
                    ? JSON.stringify(item)
                    : String(item);

                return `<li>${escapeHTML(value.trim())}</li>`;
            })
            .join("");

        formattedContent = `<ul class="comparison-list">${items}</ul>`;
    } else if (typeof content === "object") {
        formattedContent = `<pre>${escapeHTML(JSON.stringify(content, null, 2))}</pre>`;
    } else {
        const cleanContent = String(content)
            .replace(/\n{2,}/g, "\n")
            .trim();

        formattedContent = `<p>${escapeHTML(cleanContent)}</p>`;
    }

    return `
        <section class="comparison-section">
            <h3>${escapeHTML(title)}</h3>
            <div class="comparison-content">
                ${formattedContent}
            </div>
        </section>
    `;
}


function renderComparisonResult(comparison) {
    // Sometimes the API returns JSON as a string.
    if (typeof comparison === "string") {
        try {
            comparison = JSON.parse(comparison);
        } catch {
            return `
                <section class="comparison-section">
                    <h3>Comparison Result</h3>
                    <p>${escapeHTML(comparison)}</p>
                </section>
            `;
        }
    }

    if (!comparison || typeof comparison !== "object") {
        return "<p>No comparison details were returned.</p>";
    }

    const sections = [
        ["Summary", comparison.summary],
        ["Similarities", comparison.similarities],
        ["Differences", comparison.differences],
        ["Methodology Comparison", comparison.methodology_comparison],
        ["Findings Comparison", comparison.findings_comparison],
        ["Limitations", comparison.limitations_comparison],
        ["Conclusion", comparison.conclusion]
    ];

    return sections
        .map(([title, content]) =>
            renderComparisonSection(title, content)
        )
        .filter(Boolean)
        .join("");
}


// ==========================================
// KNOWLEDGE GRAPH
// ==========================================

async function loadGraph() {
    const status = document.getElementById("graph-status");

    const container = document.getElementById("knowledge-graph");

    status.textContent = "Extracting concepts and relationships…";
        container.innerHTML = `
        <div class="graph-loading">
            <div class="graph-spinner"></div>
            <strong>Analyzing your research documents...</strong>
            <span>
                Extracting concepts, identifying relationships,
                and building your knowledge graph.
                This may take a little while.
            </span>
        </div>
    `;
    try {
        const response = await fetch(`${API}/graph`);

        const result = await response.json();
        console.log("GRAPH API RESPONSE:", result);
        console.log("NODES:", result.nodes?.length);
        console.log("EDGES:", result.edges?.length);


        if (!response.ok) {
            throw new Error(result.detail || "Graph generation failed");
        }

        if (!result.nodes?.length || !result.edges?.length) {
    container.innerHTML = `
        <div class="graph-empty">
            <b>No relationships found.</b>
            <p>Upload research documents or try generating the graph again.</p>
        </div>
    `;
    status.textContent = "No graph relationships were extracted.";
    return;
}

        if (typeof cytoscape === "undefined") {
            throw new Error("Graph library could not be loaded.");
        }

        container.innerHTML = "";

        
const elements = [

    ...result.nodes.map(node => ({
        data: {
            id: node.id,
            label: node.label
        }
    })),

    ...(result.edges || []).map((edge, index) => ({
        data: {
            id: `edge-${index}`,
            source: edge.source,
            target: edge.target,
            label: edge.label,
            document: edge.document || "Unknown document",
            page: edge.page ?? "Unknown"
        }
    }))

];


        if (window.techIntelGraph) {
            window.techIntelGraph.destroy();
        }

        window.techIntelGraph = cytoscape({

            container,

            elements,

            style: [
                
                {
                    selector: "node",

                    style: {
                        "label": "data(label)",
                        "background-color": "#7186cf",
                        "color": "#4d4c5e",
                        "text-valign": "bottom",
                        "text-margin-y": 8,
                        "font-size": 13,
                        "font-family": "DM Sans",
                        "width": 48,
                        "height": 48,
                        "border-width": 2,
                        "border-color": "#e4e8fa"
                    }
                },

                {
                    selector: "edge",

                    style: {
                        "width": 1.5,
                        "line-color": "#c9cce0",
                        "target-arrow-color": "#9ca8d4",
                        "target-arrow-shape": "triangle",
                        "curve-style": "bezier",
                        "label": "data(label)",
                        "font-size": 10,
                        "color": "#858397",
                        "text-background-color": "#fff",
                        "text-background-opacity": 0.9
                    }
                },
                {
    selector: "node.dimmed",
    style: {
        "opacity": 0.15
    }
},
{
    selector: "edge.dimmed",
    style: {
        "opacity": 0.08
    }
},
{
    selector: "node.highlighted",
    style: {
        "opacity": 1,
        "background-color": "#526bb8",
        "border-color": "#aab8ed",
        "border-width": 4,
        "width": 58,
        "height": 58,
        "font-size": 15,
        "z-index": 999
    }
},
{
    selector: "edge.highlighted",
    style: {
        "opacity": 1,
        "line-color": "#7488cf",
        "target-arrow-color": "#7488cf",
        "width": 3,
        "z-index": 999
    }
}

            ],

            layout: {
                name: "cose",
                animate: true,
                animationDuration: 800,
                padding: 70,
                nodeRepulsion: 12000,
                idealEdgeLength: 150,
                edgeElasticity: 100,
                gravity: 0.15,
                numIter: 1500,
                fit: true
            }
            

        });
        // SHOW DETAILS WHEN A CONCEPT IS CLICKED
window.techIntelGraph.on("tap", "node", event => {
    const selectedNode = event.target;

window.techIntelGraph.elements().removeClass("dimmed highlighted");

window.techIntelGraph.elements().addClass("dimmed");

selectedNode.removeClass("dimmed").addClass("highlighted");

selectedNode.connectedEdges()
    .removeClass("dimmed")
    .addClass("highlighted");

selectedNode.connectedEdges().connectedNodes()
    .removeClass("dimmed")
    .addClass("highlighted");
    const node = event.target;
    const details = document.getElementById("graph-details");

    const connectedEdges = node.connectedEdges();

    if (connectedEdges.length === 0) {
        details.innerHTML = `
            <div class="graph-detail-title">${escapeHTML(node.data("label"))}</div>
            <div class="graph-details-empty">
                No connected relationships found for this concept.
            </div>
        `;
        return;
    }

    const relationshipHTML = connectedEdges.map(edge => {
        const otherNode = edge.source().id() === node.id()
            ? edge.target()
            : edge.source();

        return `
            <div class="graph-detail-item">
                <strong>${escapeHTML(edge.data("label"))}</strong>
                ${escapeHTML(otherNode.data("label"))}
                <span class="graph-detail-source">
                    Source: ${escapeHTML(edge.data("document"))}
                    · Page ${escapeHTML(edge.data("page"))}
                </span>
            </div>
        `;
    }).join("");

    details.innerHTML = `
        <div class="graph-detail-title">
            ${escapeHTML(node.data("label"))}
        </div>
        ${relationshipHTML}
    `;
});
window.techIntelGraph.on("tap", event => {
    if (event.target === window.techIntelGraph) {
        resetGraphHighlight();
    }
});
        status.textContent =
            `${result.nodes.length} concepts · ${(result.edges || []).length} relationships`;

    }catch (error) {
    container.innerHTML = `
        <div class="graph-empty">
            <b>Unable to generate graph</b>
            <p>${escapeHTML(error.message)}</p>
        </div>
    `;
    status.textContent = "Graph generation failed.";
}
}


// ==========================================
// INITIAL LOAD
// ==========================================

loadDocuments();

function resetGraphHighlight() {
    if (!window.techIntelGraph) return;

    window.techIntelGraph.elements()
        .removeClass("dimmed highlighted");

    document.getElementById("graph-details").innerHTML = `
        <div class="graph-details-empty">
            Select a concept to inspect its relationships and sources.
        </div>
    `;
}
function searchGraph() {
    const searchInput = document.getElementById("graph-search");
    const query = searchInput.value.trim().toLowerCase();

    if (!window.techIntelGraph) return;

    const nodes = window.techIntelGraph.nodes();

    nodes.removeClass("dimmed highlighted");

    if (!query) return;

    nodes.forEach(node => {
        const label = node.data("label").toLowerCase();

        if (label.includes(query)) {
            node.addClass("highlighted");
            node.connectedEdges().addClass("highlighted");
            node.connectedEdges().connectedNodes().addClass("highlighted");
        } else {
            node.addClass("dimmed");
        }
    });

    window.techIntelGraph.edges().forEach(edge => {
        if (!edge.hasClass("highlighted")) {
            edge.addClass("dimmed");
        }
    });
}