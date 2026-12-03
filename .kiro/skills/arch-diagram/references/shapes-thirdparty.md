# Third-party and external icons (draw.io library)

Systems outside AWS (source control, SaaS, payment providers, chat, on-prem) are drawn with **their own logo from
the draw.io icon library**, never with an empty or dashed box and never with an AWS icon. Every style below was
rendered in draw.io and shows the vendor logo. The images come from draw.io's own icon service
(`icons.diagrams.net`, the same library as draw.io's *Search shapes* box) or from shapes built into draw.io.

## How to pick an icon

1. **Look the system up in the table below** and copy its `image=` value exactly. Do not guess other URLs:
   a URL that does not exist renders as a blank square.
2. **Not in the table?** If you can browse the web, query draw.io's icon search, which is the same search as
   draw.io's *Search shapes* box:
   `https://app.diagrams.net/iconSearch?q=<name>&p=1&c=40`. Each result's `preview_url` is the image. Pick a
   result whose file name is the brand logo (`…/font-awesome/1/<Name>_brand.svg`,
   `…/tabler-outline/1/Brand_<Name>.svg` or `…/sap/1/SAP_SE_<Name>.svg`). Do not pick a generic glyph such as a
   star or a person. Note the choice in the delivery summary.
3. **Still nothing?** Use the generic draw.io shape for the system's kind (bottom table). For example, use the
   corporate data center for an on-prem ERP or a server for a self-hosted API. Name the vendor in the label.
4. Never fall back to an empty box. Name the fallback you used in the delivery summary.

## Style (copy; change only `image=` and the label)

```
shape=image;html=1;imageAspect=1;aspect=fixed;verticalLabelPosition=bottom;verticalAlign=top;align=center;labelBackgroundColor=none;whiteSpace=wrap;labelWidth=160;spacingTop=2;fontSize=18;fontColor=#232F3E;image=<URL>;
```

- **Size:** 100×100 on the Architecture page, 120×120 on the Flow page (same as Flow nodes).
- **Aspect:** keep `imageAspect=1`. Many logos are not square (the GitHub mark is 448×512), and `imageAspect=0`
  stretches them to fill the box, so they look squashed.
- **Label:** the same two-line label as AWS icons: a bold name, then a grey sub-line with the role. For example:
  `&lt;b&gt;GitHub&lt;/b&gt;&lt;br&gt;&lt;font style=&quot;font-size:14px;&quot; color=&quot;#6B7280&quot;&gt;source repo&lt;/font&gt;`.

## Vendor logos (verified)

`B` = `https://icons.diagrams.net/assets/`

| System | `image=` value |
|---|---|
| GitHub | `B` + `font-awesome/1/Square_GitHub_brand.svg` |
| GitLab | `B` + `font-awesome/1/Square_GitLab_brand.svg` |
| Bitbucket | `B` + `font-awesome/1/Bitbucket_brand.svg` |
| Jenkins | `B` + `font-awesome/1/Jenkins_brand.svg` |
| Docker Hub | `B` + `font-awesome/1/Docker_brand.svg` |
| Terraform Cloud | `B` + `tabler-outline/1/Brand_Terraform.svg` |
| Slack (colour) | `https://icons.diagrams.net/icon-cache1/Social_Media-2937/1_Slack_colored_svg-1005.svg` |
| Jira | `B` + `font-awesome/1/Jira_brand.svg` |
| Confluence | `B` + `font-awesome/1/Confluence_brand.svg` |
| Microsoft Teams | `B` + `tabler-outline/1/Brand_Teams.svg` |
| Microsoft (365, generic) | `B` + `font-awesome/1/Microsoft_brand.svg` |
| Stripe | `B` + `font-awesome/1/Stripe_brand.svg` |
| Shopify | `B` + `font-awesome/1/Shopify_brand.svg` |
| Salesforce | `B` + `font-awesome/1/Salesforce_brand.svg` |
| Auth0 | `B` + `tabler-outline/1/Brand_Auth0.svg` |
| MongoDB Atlas | `B` + `sap/1/SAP_SE_MongoDB.svg` |
| PostgreSQL (self-managed / on-prem) | `B` + `sap/1/SAP_SE_PostgreSQL.svg` |
| RabbitMQ / CloudAMQP | `B` + `sap/1/SAP_SE_RabbitMQ.svg` |
| Snowflake | `B` + `tabler-outline/1/Brand_Snowflake.svg` |
| Elastic Cloud | `B` + `tabler-outline/1/Brand_Elastic.svg` |
| OpenAI | `B` + `tabler-outline/1/Brand_Openai.svg` |
| Twilio | `B` + `tabler-outline/1/Brand_Twilio.svg` |
| WhatsApp | `B` + `font-awesome/1/Square_WhatsApp_brand.svg` |
| Cloudflare | `B` + `font-awesome/1/Cloudflare_brand.svg` |
| Sentry | `B` + `tabler-outline/1/Brand_Sentry.svg` |
| Microsoft Azure | `B` + `tabler-outline/1/Brand_Azure.svg` |

**Built into draw.io** (no URL; use the style as given instead of `shape=image`):

| System | style |
|---|---|
| PayPal (colour) | `shape=mxgraph.weblogos.paypal;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;` |
| Google (colour) | `shape=mxgraph.weblogos.google;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;` |
| Microsoft Entra ID / Azure AD | `image;aspect=fixed;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;image=img/lib/azure2/identity/Azure_Active_Directory.svg;` |

## Generic fallbacks (built into draw.io)

| Kind | style |
|---|---|
| On-prem data center, ERP, core banking | `sketch=0;outlineConnect=0;dashed=0;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;fillColor=#7D8998;strokeColor=none;shape=mxgraph.aws4.corporate_data_center;` |
| Self-hosted server / partner API | `sketch=0;outlineConnect=0;dashed=0;html=1;verticalLabelPosition=bottom;verticalAlign=top;align=center;fillColor=#7D8998;strokeColor=none;shape=mxgraph.aws4.traditional_server;` |
| Mobile app / browser client | AWS `mobile_client` / `client` (`shapes-aws.md`) |

## Where external icons go

- **Source control and external CI** (GitHub, GitLab, Bitbucket, Jenkins): on the Architecture page, **left of the
  AWS Cloud**, level with the CI/CD card, with an edge into it (cheatsheet, "External systems"). On the Flow page,
  put it in the actor column of the CI/CD track, and draw step `C1` from it to the pipeline.
- **Everything else** (SaaS, payments, chat, partner APIs, on-prem): **right of the AWS Cloud**, in a titled
  card (`ext-*`, "Third-party"), level with the card or service it connects to, with an edge to that card or service.
- Every external icon has at least one edge. An external system with no connection is not drawn.
