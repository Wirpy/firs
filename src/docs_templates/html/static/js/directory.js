// Filter the reference rows and the jump menu from the same economy data.
(() => {
    const filters = document.querySelector(".economy-filter");
    const menu = document.getElementById("jumpmenu");
    const count = document.getElementById("entry-count");
    const [placeholder, ...options] = menu.options;
    const entries = options.map(option => {
        const article = document.getElementById(option.value.slice(1)).closest("article");
        return {option, article, rows: article.querySelectorAll("tr[data-economy]")};
    });

    function filter(economy) {
        const visible = [];
        for (const {option, article, rows} of entries) {
            let matches = !economy;
            for (const row of rows) {
                row.hidden = !!economy && row.dataset.economy !== economy;
                if (!row.hidden) matches = true;
            }
            article.hidden = !matches;
            if (matches) visible.push(option);
        }
        for (const button of filters.querySelectorAll("button")) {
            button.setAttribute("aria-pressed", String(button.dataset.filter === economy));
        }
        count.textContent = visible.length;
        menu.replaceChildren(placeholder, ...visible);
        menu.selectedIndex = 0;
    }

    filters.addEventListener("click", event => {
        const button = event.target.closest("button");
        if (button) filter(button.dataset.filter);
    });
    // History or a pasted fragment can point to an entry outside the filter.
    window.addEventListener("hashchange", () => {
        const target = document.getElementById(location.hash.slice(1));
        if (target?.closest("article[hidden]")) {
            filter("");
            target.scrollIntoView();
        }
    });
    filters.hidden = false;
})();
