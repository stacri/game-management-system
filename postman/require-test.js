{
    const testOrigin = "http://127.0.0.1:8001";

    function blockRegressionRequest(message) {
        console.error("GMS regression request blocked: " + message);
        pm.execution.skipRequest();
    }

    const requestUrl = pm.variables.replaceIn(pm.request.url.toString());
    if (pm.environment.get("baseURL") !== testOrigin ||
        !(requestUrl === testOrigin || requestUrl.startsWith(testOrigin + "/"))) {
        blockRegressionRequest("Select the GMS TEST environment and use its baseURL.");
    } else {
        pm.sendRequest({
            url: testOrigin + "/",
            method: "GET",
            header: { "Cache-Control": "no-cache", "X-GMS-Identity-Probe": "1" }
        }, function (error, response) {
            if (error || !response || response.code !== 200 ||
                response.headers.get("X-GMS-Environment") !== "TEST" ||
                response.headers.get("X-GMS-Environment-Origin") !== testOrigin) {
                blockRegressionRequest("The server did not confirm that it is running in TEST.");
            }
        });
    }
}
