from typing import Optional

from wox_plugin import (
    ActionContext,
    Context,
    LogLevel,
    Plugin,
    PluginInitParams,
    PublicAPI,
    Query,
    QueryResponse,
    QueryResultRestore,
    RestoreQueryResultRequest,
    Result,
    ResultAction,
    WoxImage,
    WoxImageType,
)


class MyPlugin(Plugin):
    api: PublicAPI

    async def init(self, ctx: Context, init_params: PluginInitParams) -> None:
        self.api = init_params.api

    async def action(self, ctx: Context, actionContext: ActionContext):
        await self.api.log(ctx, LogLevel.INFO, actionContext.context_data.get("search_term", ""))
        await self.api.notify(ctx, "Action executed!")

    def _build_result(self, search_term: str) -> Result:
        # Mark durable results with identity_key + restore so Homepage, Result Hotkeys,
        # and Result Aliases can restore them. Omit restore on prompts or error rows.
        restore = QueryResultRestore(data={"search_term": search_term}) if search_term else None
        return Result(
            title=f"you typed {search_term}",
            sub_title="Example result",
            icon=WoxImage(
                image_type=WoxImageType.RELATIVE,
                image_data="images/app.svg",
            ),
            identity_key=f"example:{search_term}" if search_term else "",
            restore=restore,
            actions=[
                ResultAction(
                    name="My Action",
                    icon=WoxImage(
                        image_type=WoxImageType.RELATIVE,
                        image_data="images/app.svg",
                    ),
                    prevent_hide_after_action=True,
                    context_data={"search_term": search_term},
                    action=self.action,
                )
            ],
        )

    async def query(self, ctx: Context, query: Query) -> QueryResponse:
        search_term = query.search.lower().strip() if query.search else ""
        return QueryResponse(results=[self._build_result(search_term)])

    async def restore_query_result(self, ctx: Context, request: RestoreQueryResultRequest) -> Optional[Result]:
        search_term = request.data.get("search_term", "").strip()
        if not search_term:
            return None
        return self._build_result(search_term)


plugin = MyPlugin()
