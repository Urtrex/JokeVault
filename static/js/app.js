/* ==========================================================================
   JokeVault frontend
   Talks to the Flask JSON API and drives the cyberpunk interface.
   ========================================================================== */

(function () {
    "use strict";

    const config = window.JOKEVAULT || {};
    const categories = config.categories || [];
    const categoryLabels = config.categoryLabels || {};

    const ACTIVE_PILL =
        "shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-xs font-bold bg-gradient-to-r from-purple-600 to-pink-600 text-white border border-purple-400/50 shadow-[0_0_14px_rgba(168,85,247,0.35)] transition-all";
    const INACTIVE_PILL =
        "shrink-0 min-h-[40px] px-3.5 py-1.5 rounded-xl text-xs font-semibold border transition-all";

    const THEMES = {
        random: {
            emoji: "🎲",
            text: "text-purple-300",
            badge: "bg-purple-500/15 text-purple-300 border-purple-400/35",
            strip: "from-purple-400 to-pink-500",
            cardBorder: "border-purple-500/35 hover:border-purple-400/70",
            pill: "bg-[#12141E] text-purple-300 border-purple-500/30 hover:border-purple-400/70",
        },
        programming: {
            emoji: "💻",
            text: "text-cyan-300",
            badge: "bg-cyan-500/15 text-cyan-300 border-cyan-400/35",
            strip: "from-cyan-400 to-purple-500",
            cardBorder: "border-cyan-500/35 hover:border-cyan-400/70",
            pill: "bg-[#12141E] text-cyan-300 border-cyan-500/30 hover:border-cyan-400/70",
        },
        "dad-jokes": {
            emoji: "👨",
            text: "text-emerald-300",
            badge: "bg-emerald-500/15 text-emerald-300 border-emerald-400/35",
            strip: "from-emerald-400 to-cyan-500",
            cardBorder: "border-emerald-500/35 hover:border-emerald-400/70",
            pill: "bg-[#12141E] text-emerald-300 border-emerald-500/30 hover:border-emerald-400/70",
        },
        pun: {
            emoji: "🎭",
            text: "text-amber-300",
            badge: "bg-amber-500/15 text-amber-300 border-amber-400/35",
            strip: "from-amber-400 to-pink-500",
            cardBorder: "border-amber-500/35 hover:border-amber-400/70",
            pill: "bg-[#12141E] text-amber-300 border-amber-500/30 hover:border-amber-400/70",
        },
        misc: {
            emoji: "✨",
            text: "text-pink-300",
            badge: "bg-pink-500/15 text-pink-300 border-pink-400/35",
            strip: "from-pink-400 to-purple-500",
            cardBorder: "border-pink-500/35 hover:border-pink-400/70",
            pill: "bg-[#12141E] text-pink-300 border-pink-500/30 hover:border-pink-400/70",
        },
        spooky: {
            emoji: "👻",
            text: "text-violet-300",
            badge: "bg-violet-500/15 text-violet-300 border-violet-400/35",
            strip: "from-violet-400 to-purple-600",
            cardBorder: "border-violet-500/35 hover:border-violet-400/70",
            pill: "bg-[#12141E] text-violet-300 border-violet-500/30 hover:border-violet-400/70",
        },
        christmas: {
            emoji: "🎄",
            text: "text-rose-300",
            badge: "bg-rose-500/15 text-rose-300 border-rose-400/35",
            strip: "from-rose-400 to-emerald-500",
            cardBorder: "border-rose-500/35 hover:border-rose-400/70",
            pill: "bg-[#12141E] text-rose-300 border-rose-500/30 hover:border-rose-400/70",
        },
        dark: {
            emoji: "🖤",
            text: "text-slate-300",
            badge: "bg-slate-500/15 text-slate-300 border-slate-400/35",
            strip: "from-slate-400 to-purple-600",
            cardBorder: "border-slate-500/35 hover:border-slate-400/70",
            pill: "bg-[#12141E] text-slate-300 border-slate-500/30 hover:border-slate-400/70",
        },
    };

    const SOURCE_LABELS = {
        icanhazdadjoke: "icanhazdadjoke",
        jokeapi: "JokeAPI",
        custom: "Custom",
        unknown: "Saved",
    };

    const SEEN_STORAGE_KEY = "jokevault.seen";

    const state = {
        activeTab: "discover",
        searchMode: "category",
        selectedCategory: "random",
        favFilter: "all",
        currentJoke: null,
        lastRequest: null,
        favorites: [],
        savedIds: new Set(),
        seenIds: new Set(),
    };

    const els = {
        navDiscover: document.getElementById("nav-discover"),
        navFavorites: document.getElementById("nav-favorites"),
        favBadge: document.getElementById("fav-badge"),

        viewDiscover: document.getElementById("view-discover"),
        viewFavorites: document.getElementById("view-favorites"),

        subtabCategory: document.getElementById("subtab-category"),
        subtabKeyword: document.getElementById("subtab-keyword"),
        panelCategory: document.getElementById("panel-category"),
        panelKeyword: document.getElementById("panel-keyword"),
        categoryPills: document.getElementById("category-pills"),
        getJokeButton: document.getElementById("btn-get-joke"),

        sourceSelect: document.getElementById("source-select"),
        keywordInput: document.getElementById("keyword-input"),
        searchButton: document.getElementById("btn-search-joke"),

        jokeStage: document.getElementById("joke-stage"),
        jokeAccent: document.getElementById("joke-stage-accent"),
        jokeSetup: document.getElementById("joke-setup"),
        punchlineWrapper: document.getElementById("punchline-wrapper"),
        jokePunchline: document.getElementById("joke-punchline"),
        jokeCatBadge: document.getElementById("joke-cat-badge"),
        jokeSourceBadge: document.getElementById("joke-source-badge"),
        jokeIdTag: document.getElementById("joke-id-tag"),

        saveButton: document.getElementById("btn-save-joke"),
        saveLabel: document.getElementById("btn-save-label"),
        heartIcon: document.getElementById("heart-icon"),
        copyButton: document.getElementById("btn-copy-joke"),
        nextButton: document.getElementById("btn-next-joke"),

        favFilterPills: document.getElementById("fav-filter-pills"),
        favoritesList: document.getElementById("favorites-list"),
        favoritesEmpty: document.getElementById("favorites-empty"),
        favoritesEmptyTitle: document.getElementById("favorites-empty-title"),
        favoritesEmptyText: document.getElementById("favorites-empty-text"),
        refreshFavorites: document.getElementById("btn-refresh-favorites"),
        clearFavorites: document.getElementById("btn-clear-favorites"),
        emptyDiscover: document.getElementById("btn-empty-discover"),

        toast: document.getElementById("toast"),
        toastMessage: document.getElementById("toast-message"),
    };

    // ---------------------------------------------------------------------
    // Helpers
    // ---------------------------------------------------------------------

    function themeFor(category) {
        return THEMES[category] || THEMES.random;
    }

    function labelFor(category) {
        if (!category || category === "random") {
            return "Random";
        }
        if (categoryLabels[category]) {
            return categoryLabels[category];
        }
        return category
            .replace(/-/g, " ")
            .replace(/\b\w/g, function (letter) {
                return letter.toUpperCase();
            });
    }

    function allCategories() {
        return [{ key: "random", label: "Surprise me (random)" }].concat(categories);
    }

    function canUseCurrentJoke() {
        return Boolean(
            state.currentJoke &&
                state.currentJoke.id &&
                state.currentJoke.id !== "N/A"
        );
    }

    function loadSeenIds() {
        try {
            const raw = window.sessionStorage.getItem(SEEN_STORAGE_KEY);
            if (!raw) {
                return new Set();
            }
            const parsed = JSON.parse(raw);
            return new Set(
                Array.isArray(parsed) ? parsed.map(String) : []
            );
        } catch (error) {
            return new Set();
        }
    }

    function saveSeenIds() {
        try {
            window.sessionStorage.setItem(
                SEEN_STORAGE_KEY,
                JSON.stringify(Array.from(state.seenIds))
            );
        } catch (error) {
            // Storage can be unavailable (private mode); dedupe still works
            // for the current page in that case.
        }
    }

    function markJokeSeen(joke) {
        if (!joke || joke.id === undefined || joke.id === null) {
            return;
        }
        const id = String(joke.id);
        if (id && id !== "N/A" && !state.seenIds.has(id)) {
            state.seenIds.add(id);
            saveSeenIds();
        }
    }

    function seenParam() {
        return Array.from(state.seenIds).join(",");
    }

    async function requestJson(url, options) {
        const response = await fetch(url, options || {});
        let data = {};

        try {
            data = await response.json();
        } catch (error) {
            data = {};
        }

        if (!response.ok) {
            throw new Error(
                data.message || "Request failed (" + response.status + ")."
            );
        }

        return data;
    }

    let toastTimer;
    function showToast(message) {
        els.toastMessage.textContent = message || "";
        els.toast.classList.remove("opacity-0", "translate-y-2");
        clearTimeout(toastTimer);
        toastTimer = setTimeout(function () {
            els.toast.classList.add("opacity-0", "translate-y-2");
        }, 2200);
    }

    async function copyText(text) {
        try {
            if (navigator.clipboard && window.isSecureContext) {
                await navigator.clipboard.writeText(text);
            } else {
                const textarea = document.createElement("textarea");
                textarea.value = text;
                textarea.style.position = "fixed";
                textarea.style.opacity = "0";
                document.body.appendChild(textarea);
                textarea.select();
                document.execCommand("copy");
                document.body.removeChild(textarea);
            }
            showToast("Joke copied to clipboard!");
        } catch (error) {
            showToast("Could not copy text.");
        }
    }

    function jokeToText(joke) {
        if (!joke) {
            return "";
        }
        const setup = joke.setup || joke.joke || "";
        return joke.punchline ? setup + "\n\n" + joke.punchline : setup;
    }

    // ---------------------------------------------------------------------
    // Navigation
    // ---------------------------------------------------------------------

    function styleNav(tab) {
        const active =
            "min-h-[42px] px-4 py-1.5 rounded-lg text-xs sm:text-sm font-bold transition-all flex items-center justify-center gap-2 bg-gradient-to-r from-purple-600 to-pink-600 text-white shadow-[0_0_15px_rgba(168,85,247,0.45)] border border-purple-400/40";
        const inactive =
            "min-h-[42px] px-4 py-1.5 rounded-lg text-xs sm:text-sm font-bold transition-all flex items-center justify-center gap-2 text-[#8E96AA] hover:text-slate-100";

        els.navDiscover.className = tab === "discover" ? active : inactive;
        els.navFavorites.className = tab === "favorites" ? active : inactive;
    }

    function switchTab(tab) {
        state.activeTab = tab;
        const isDiscover = tab === "discover";

        els.viewDiscover.classList.toggle("hidden", !isDiscover);
        els.viewFavorites.classList.toggle("hidden", isDiscover);
        styleNav(tab);

        if (!isDiscover) {
            loadFavorites();
        }
    }

    function setSearchMode(mode) {
        state.searchMode = mode;
        const isCategory = mode === "category";

        els.panelCategory.classList.toggle("hidden", !isCategory);
        els.panelKeyword.classList.toggle("hidden", isCategory);

        const active =
            "px-3 py-1.5 rounded-lg text-xs font-bold bg-purple-600/90 text-white border border-purple-400/40 shadow-[0_0_10px_rgba(168,85,247,0.3)] transition-all";
        const inactive =
            "px-3 py-1.5 rounded-lg text-xs font-bold text-[#8E96AA] hover:text-white transition-all";

        els.subtabCategory.className = isCategory ? active : inactive;
        els.subtabKeyword.className = isCategory ? inactive : active;
    }

    // ---------------------------------------------------------------------
    // Category and filter pills
    // ---------------------------------------------------------------------

    function renderCategoryPills() {
        els.categoryPills.innerHTML = "";

        allCategories().forEach(function (category) {
            const theme = themeFor(category.key);
            const button = document.createElement("button");
            button.type = "button";
            button.dataset.cat = category.key;
            button.className =
                "cat-pill " +
                (state.selectedCategory === category.key
                    ? ACTIVE_PILL
                    : INACTIVE_PILL + " " + theme.pill);
            button.textContent = theme.emoji + " " + category.label;
            button.addEventListener("click", function () {
                selectCategory(category.key);
            });
            els.categoryPills.appendChild(button);
        });
    }

    function selectCategory(key) {
        state.selectedCategory = key;
        renderCategoryPills();
    }

    function renderFavFilterPills() {
        els.favFilterPills.innerHTML = "";

        const filters = [
            { key: "all", label: "All categories" },
        ].concat(categories);

        filters.forEach(function (category) {
            const theme = themeFor(category.key);
            const active = state.favFilter === category.key;
            const button = document.createElement("button");
            button.type = "button";
            button.dataset.favCat = category.key;
            button.className =
                "fav-filter-pill " +
                (active
                    ? ACTIVE_PILL
                    : INACTIVE_PILL + " " + theme.pill);
            button.textContent = theme.emoji + " " + category.label;
            button.addEventListener("click", function () {
                state.favFilter = category.key;
                renderFavFilterPills();
                renderFavorites();
            });
            els.favFilterPills.appendChild(button);
        });
    }

    // ---------------------------------------------------------------------
    // Joke display
    // ---------------------------------------------------------------------

    function updateSaveButtonUI() {
        const usable = canUseCurrentJoke();
        const saved =
            usable && state.savedIds.has(String(state.currentJoke.id));

        els.saveButton.disabled = !usable;
        els.copyButton.disabled = !usable;

        els.heartIcon.setAttribute("fill", saved ? "currentColor" : "none");
        els.saveLabel.textContent = saved ? "Saved" : "Save";

        if (saved) {
            els.saveButton.className =
                "flex-1 sm:flex-initial min-h-[44px] px-4 py-2 rounded-xl border border-pink-400/60 bg-gradient-to-r from-purple-600 to-pink-600 text-white text-xs sm:text-sm font-bold shadow-[0_0_15px_rgba(236,72,153,0.4)] transition-all flex items-center justify-center gap-2";
        } else {
            els.saveButton.className =
                "flex-1 sm:flex-initial min-h-[44px] px-4 py-2 rounded-xl border border-pink-500/40 bg-[#12141E] hover:border-pink-400 text-pink-300 text-xs sm:text-sm font-bold transition-all flex items-center justify-center gap-2 disabled:opacity-40 disabled:cursor-not-allowed";
        }
    }

    function showJoke(joke) {
        state.currentJoke = joke;
        markJokeSeen(joke);
        const theme = themeFor(joke.category);

        els.jokeStage.classList.remove("animate-pop");
        void els.jokeStage.offsetWidth;
        els.jokeStage.classList.add("animate-pop");

        els.jokeSetup.textContent = joke.setup || joke.joke || "";

        if (joke.punchline) {
            els.punchlineWrapper.classList.remove("hidden");
            els.jokePunchline.textContent = joke.punchline;
        } else {
            els.punchlineWrapper.classList.add("hidden");
            els.jokePunchline.textContent = "";
        }

        els.jokeCatBadge.textContent =
            theme.emoji + " " + labelFor(joke.category);
        els.jokeCatBadge.className =
            "telemetry-value text-xs sm:text-sm font-bold " + theme.text;

        els.jokeSourceBadge.textContent =
            SOURCE_LABELS[joke.source] || joke.source || "Saved";
        els.jokeIdTag.textContent = joke.id ? "#" + joke.id : "—";

        els.jokeAccent.className =
            "absolute top-0 bottom-0 left-0 w-1 bg-gradient-to-b " +
            theme.strip;

        updateSaveButtonUI();
    }

    function setBusy(busy) {
        els.getJokeButton.disabled = busy;
        els.nextButton.disabled = busy;
        els.searchButton.disabled = busy;
    }

    async function fetchJoke() {
        const category = state.selectedCategory;
        state.lastRequest = { type: "category", category: category };

        const params = new URLSearchParams({ category: category });
        if (canUseCurrentJoke()) {
            params.set("exclude", state.currentJoke.id);
        }
        if (state.seenIds.size) {
            params.set("seen", seenParam());
        }

        setBusy(true);
        try {
            const data = await requestJson(
                "/api/joke?" + params.toString()
            );
            showJoke(data.joke);
        } catch (error) {
            showToast(error.message);
        } finally {
            setBusy(false);
        }
    }

    async function searchJoke() {
        const keyword = els.keywordInput.value.trim();
        const source = els.sourceSelect.value;

        if (!keyword) {
            showToast("Please enter a search term.");
            els.keywordInput.focus();
            return;
        }

        state.lastRequest = {
            type: "search",
            source: source,
            keyword: keyword,
        };

        const params = new URLSearchParams({ keyword: keyword, source: source });
        if (canUseCurrentJoke()) {
            params.set("exclude", state.currentJoke.id);
        }
        if (state.seenIds.size) {
            params.set("seen", seenParam());
        }

        setBusy(true);
        try {
            const data = await requestJson(
                "/api/search?" + params.toString()
            );
            showJoke(data.joke);
        } catch (error) {
            showToast(error.message);
        } finally {
            setBusy(false);
        }
    }

    function nextJoke() {
        if (state.lastRequest && state.lastRequest.type === "search") {
            searchJoke();
            return;
        }
        fetchJoke();
    }

    // ---------------------------------------------------------------------
    // Favorites
    // ---------------------------------------------------------------------

    async function loadFavorites() {
        try {
            const data = await requestJson("/api/favorites");
            state.favorites = [];

            (data.groups || []).forEach(function (group) {
                (group.jokes || []).forEach(function (joke) {
                    state.favorites.push(joke);
                });
            });

            state.savedIds = new Set(
                state.favorites.map(function (joke) {
                    return String(joke.id);
                })
            );

            els.favBadge.textContent = String(data.total || 0);
            renderFavorites();
            updateSaveButtonUI();
        } catch (error) {
            showToast(error.message);
        }
    }

    function createFavoriteCard(joke) {
        const theme = themeFor(joke.category);
        const card = document.createElement("div");
        card.className =
            "cyber-tile p-4 rounded-xl border flex flex-col gap-2 relative overflow-hidden " +
            theme.cardBorder;

        const strip = document.createElement("div");
        strip.className =
            "absolute top-0 bottom-0 left-0 w-1 bg-gradient-to-b " +
            theme.strip;
        card.appendChild(strip);

        const header = document.createElement("div");
        header.className =
            "flex items-center justify-between gap-2 pl-1.5";

        const meta = document.createElement("div");
        meta.className = "flex items-center gap-2 flex-wrap";

        const badge = document.createElement("span");
        badge.className =
            "px-2 py-0.5 rounded text-[11px] font-mono font-bold border " +
            theme.badge;
        badge.textContent = theme.emoji + " " + labelFor(joke.category);
        meta.appendChild(badge);

        const source = document.createElement("span");
        source.className = "text-[11px] font-mono text-[#8E96AA]";
        source.textContent =
            "// " + (SOURCE_LABELS[joke.source] || joke.source || "Saved");
        meta.appendChild(source);

        const actions = document.createElement("div");
        actions.className = "flex items-center gap-1";

        const copy = document.createElement("button");
        copy.type = "button";
        copy.title = "Copy";
        copy.className =
            "p-2 rounded-lg text-cyan-300 hover:bg-cyan-500/15 transition-colors";
        copy.innerHTML =
            '<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z"></path></svg>';
        copy.addEventListener("click", function () {
            copyText(jokeToText(joke));
        });
        actions.appendChild(copy);

        const remove = document.createElement("button");
        remove.type = "button";
        remove.title = "Remove";
        remove.className =
            "p-2 rounded-lg text-pink-400 hover:bg-pink-500/15 transition-colors";
        remove.innerHTML =
            '<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24"><path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16"></path></svg>';
        remove.addEventListener("click", function () {
            removeFavorite(joke, remove);
        });
        actions.appendChild(remove);

        header.appendChild(meta);
        header.appendChild(actions);
        card.appendChild(header);

        const setup = document.createElement("p");
        setup.className =
            "text-sm font-bold text-slate-100 pl-1.5";
        setup.textContent = joke.setup || joke.joke || "";
        card.appendChild(setup);

        if (joke.punchline) {
            const punchline = document.createElement("p");
            punchline.className =
                "text-sm font-bold text-slate-100 pl-1.5";
            punchline.textContent = joke.punchline;
            card.appendChild(punchline);
        }

        return card;
    }

    function renderFavorites() {
        els.favoritesList.innerHTML = "";

        const filtered =
            state.favFilter === "all"
                ? state.favorites
                : state.favorites.filter(function (joke) {
                      return joke.category === state.favFilter;
                  });

        if (!filtered.length) {
            const filteredView = state.favFilter !== "all";
            els.favoritesEmptyTitle.textContent = filteredView
                ? "Nothing in this category"
                : "No favorites yet";
            els.favoritesEmptyText.textContent = filteredView
                ? "Save a joke from this category or pick another filter."
                : "Save a joke from the Discover tab to store it in your humor vault.";
            els.favoritesEmpty.classList.remove("hidden");
            return;
        }

        els.favoritesEmpty.classList.add("hidden");
        filtered.forEach(function (joke) {
            els.favoritesList.appendChild(createFavoriteCard(joke));
        });
    }

    async function removeFavorite(joke, button) {
        button.disabled = true;
        const params = new URLSearchParams({ category: joke.category });

        try {
            const data = await requestJson(
                "/api/favorites/" +
                    encodeURIComponent(joke.id) +
                    "?" +
                    params.toString(),
                { method: "DELETE" }
            );
            showToast(data.message);
            await loadFavorites();
        } catch (error) {
            showToast(error.message);
            button.disabled = false;
        }
    }

    async function toggleSaveCurrentJoke() {
        if (!canUseCurrentJoke()) {
            return;
        }

        const joke = state.currentJoke;
        const id = String(joke.id);

        els.saveButton.disabled = true;

        try {
            if (state.savedIds.has(id)) {
                const params = new URLSearchParams({
                    category: joke.category,
                });
                const data = await requestJson(
                    "/api/favorites/" +
                        encodeURIComponent(id) +
                        "?" +
                        params.toString(),
                    { method: "DELETE" }
                );
                showToast(data.message);
            } else {
                const data = await requestJson("/api/favorites", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({
                        joke: joke,
                        category: joke.category,
                    }),
                });
                showToast(data.message);
            }

            await loadFavorites();
        } catch (error) {
            showToast(error.message);
            updateSaveButtonUI();
        }
    }

    async function clearAllFavorites() {
        if (!state.favorites.length) {
            showToast("No favorites to clear.");
            return;
        }

        const confirmed = window.confirm(
            "Delete ALL favorite jokes? This cannot be undone!"
        );
        if (!confirmed) {
            return;
        }

        try {
            const data = await requestJson("/api/favorites", {
                method: "DELETE",
            });
            showToast(data.message);
            await loadFavorites();
        } catch (error) {
            showToast(error.message);
        }
    }

    // ---------------------------------------------------------------------
    // Event wiring and initialisation
    // ---------------------------------------------------------------------

    els.navDiscover.addEventListener("click", function () {
        switchTab("discover");
    });
    els.navFavorites.addEventListener("click", function () {
        switchTab("favorites");
    });

    els.subtabCategory.addEventListener("click", function () {
        setSearchMode("category");
    });
    els.subtabKeyword.addEventListener("click", function () {
        setSearchMode("keyword");
    });

    els.getJokeButton.addEventListener("click", fetchJoke);
    els.nextButton.addEventListener("click", nextJoke);
    els.searchButton.addEventListener("click", searchJoke);
    els.keywordInput.addEventListener("keydown", function (event) {
        if (event.key === "Enter") {
            event.preventDefault();
            searchJoke();
        }
    });

    els.saveButton.addEventListener("click", toggleSaveCurrentJoke);
    els.copyButton.addEventListener("click", function () {
        if (state.currentJoke) {
            copyText(jokeToText(state.currentJoke));
        }
    });

    els.refreshFavorites.addEventListener("click", loadFavorites);
    els.clearFavorites.addEventListener("click", clearAllFavorites);
    els.emptyDiscover.addEventListener("click", function () {
        switchTab("discover");
    });

    renderCategoryPills();
    renderFavFilterPills();
    setSearchMode("category");
    switchTab("discover");
    state.seenIds = loadSeenIds();
    loadFavorites();
})();
