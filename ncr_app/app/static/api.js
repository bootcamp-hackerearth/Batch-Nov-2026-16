async function api(url, method = "GET", body = null) {
    const options = {
        method: method,
        headers: {
            "Content-Type": "application/json"
        }
    };

    if (body) {
        options.body = JSON.stringify(body);
    }

    const response = await fetch("/api/v1" + url, options);
    const data = await response.json();

    if (!response.ok) {
        throw new Error(data.error);
    }

    return data;
}