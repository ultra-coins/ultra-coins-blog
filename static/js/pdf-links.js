// Enhance links to PDF files in articles (loaded only by pages that link to a PDF).
//
//   資料: <a href="xxx.pdf">Title</a>
// becomes
//   資料: <a href="xxx.pdf" target="_blank">Title</a> PDF [表示] [別タブで開く] [ダウンロード]
//
// "表示" opens an inline viewer under the link. The PDF is loaded only then.
// Browsers that cannot show PDFs inline (e.g. Chrome on Android) get no
// "表示" button; "別タブで開く" is always there.
// Without JavaScript the links stay plain links.
// Only PDFs of this site are enhanced: other sites may forbid embedding, and
// the download attribute needs the same origin.
//
// Loaded as a module, so nothing leaks into the global scope.

const canViewInline = navigator.pdfViewerEnabled !== false;
let viewerCount = 0;

function button(label, className) {
  const element = document.createElement("button");
  element.type = "button";
  element.className = className;
  element.textContent = label;
  return element;
}

function actionLink(href, label, accessibleName) {
  const element = document.createElement("a");
  element.className = "pdf-action";
  element.href = href;
  element.textContent = label;
  element.setAttribute("aria-label", accessibleName);
  return element;
}

function createViewer(name, id) {
  const viewer = document.createElement("div");
  viewer.className = "pdf-viewer";
  viewer.id = id;
  viewer.hidden = true;

  const frame = document.createElement("iframe");
  frame.title = `${name} (PDF)`;
  frame.className = "pdf-viewer-frame";
  viewer.append(frame);
  return viewer;
}

function enhance(link) {
  const name = link.textContent.trim();
  link.target = "_blank";
  link.rel = "noopener";

  const actions = document.createElement("span");
  actions.className = "pdf-actions";

  const badge = document.createElement("span");
  badge.className = "pdf-badge";
  badge.textContent = "PDF";
  actions.append(badge);

  let viewer = null;
  if (canViewInline) {
    const id = `pdf-viewer-${++viewerCount}`;
    const toggle = button("表示", "pdf-action");
    toggle.setAttribute("aria-expanded", "false");
    toggle.setAttribute("aria-controls", id);
    toggle.setAttribute("aria-label", `${name} を表示`);
    viewer = createViewer(name, id);

    toggle.addEventListener("click", () => {
      const open = viewer.hidden;
      const frame = viewer.querySelector("iframe");
      if (open && !frame.src) {
        // Load on first open; hide the thumbnail pane and fit the page width
        frame.src = `${link.href}#navpanes=0&view=FitH`;
      }
      viewer.hidden = !open;
      toggle.setAttribute("aria-expanded", String(open));
      toggle.textContent = open ? "閉じる" : "表示";
      toggle.setAttribute("aria-label", `${name} を${toggle.textContent}`);
      if (open) {
        viewer.scrollIntoView({ block: "nearest", behavior: "smooth" });
      }
    });
    actions.append(toggle);
  }

  const newTab = actionLink(link.href, "別タブで開く", `${name} を別タブで開く`);
  newTab.target = "_blank";
  newTab.rel = "noopener";

  const download = actionLink(link.href, "ダウンロード", `${name} をダウンロード`);
  download.download = "";
  actions.append(newTab, download);

  link.after(actions);
  if (viewer) {
    // Under the whole list item / paragraph, not inside the line
    const block = link.closest("li, p") ?? link.parentElement;
    const nested = block.querySelector(":scope > ul, :scope > ol");
    block.insertBefore(viewer, nested);
  }
}

for (const link of document.querySelectorAll('.prose a[href$=".pdf" i]')) {
  if (link.origin === location.origin) {
    enhance(link);
  }
}
