// CloudFront Function (viewer-request + viewer-response)
//Note: CloudFront Functions run at edge locations within the 2M/mo Always-Free tier.

function handler(event) {
  var context = event.context;

  if (context.eventType === "viewer-request") {
    var request = event.request;
    var uri = request.uri;

    if (uri === "/") {
      request.uri = "/index.html";
    } else if (uri.slice(-1) === "/") {
      request.uri = uri + "index.html";
    } else if (uri.indexOf(".") === -1) {
      request.uri = uri + ".html";
    }
    return request;
  }

  var response = event.response;
  var headers = response.headers;

  headers["strict-transport-security"] = {
    value: "max-age=31536000; includeSubDomains; preload"
  };
  headers["content-security-policy"] = {
    value: "default-src 'self'; script-src 'self'; style-src 'self'; font-src 'self'; img-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self' mailto:"
  };
  headers["x-content-type-options"] = { value: "nosniff" };
  headers["x-frame-options"] = { value: "DENY" };
  headers["referrer-policy"] = { value: "strict-origin-when-cross-origin" };
  headers["permissions-policy"] = {
    value: "camera=(), microphone=(), geolocation=(), payment=()"
  };

  return response;
}
