const itemSelect = document.getElementById("item_id");
const itemDescription = document.getElementById("item-description");
const itemNote = document.getElementById("item-note");
const retryItems = document.getElementById("retry-items");

function showItemDetails() {
    const option = itemSelect.selectedOptions[0];
    itemDescription.textContent = itemSelect.value ? option.dataset.description : "";
    itemNote.textContent = itemSelect.value ? `Item family · ${option.dataset.family}` : "";
}

async function loadItems() {
    itemSelect.disabled = true;
    itemSelect.replaceChildren(new Option("Loading items…", ""));
    showItemDetails();
    retryItems.hidden = true;

    try {
        const response = await fetch("/api/v1/items", {
            cache: "no-store",
            signal: AbortSignal.timeout(10000)
        });
        if (!response.ok) throw new Error("Item catalogue unavailable");

        const items = await response.json();
        if (!Array.isArray(items)) throw new Error("Invalid item catalogue");
        if (!items.length) {
            itemSelect.options[0].text = "No items available";
            itemNote.textContent = "The item catalogue is empty.";
            retryItems.hidden = false;
            return;
        }

        const options = items.map(item => {
            if (!item?.item_id || !item.description || !item.item_family) {
                throw new Error("Incomplete item details");
            }
            const option = new Option(`${item.item_id} · ${item.description}`, item.item_id);
            option.dataset.description = item.description;
            option.dataset.family = item.item_family;
            return option;
        });
        itemSelect.replaceChildren(new Option("Select an item", ""), ...options);
        itemSelect.disabled = false;
        showItemDetails();
    } catch {
        itemSelect.options[0].text = "Items unavailable";
        itemNote.textContent = "Could not load items. Check the connection and try again.";
        retryItems.hidden = false;
    }
}

itemSelect.addEventListener("change", showItemDetails);
retryItems.addEventListener("click", loadItems);
loadItems();
