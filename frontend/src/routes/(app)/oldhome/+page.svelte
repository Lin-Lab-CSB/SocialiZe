<script>
	import CameraView from "$lib/components/CameraView/CameraView.svelte";
	import ControlPanel from "$lib/components/ControlPanel/ControlPanel.svelte";
	import PreviewPanel from "$lib/components/PreviewPanel/PreviewPanel.svelte";

	import { activeViews } from "$lib/stores/statusStore";
</script>

<div class="h-full mx-auto flex flex-row justify-center p-3">
	<ControlPanel class="mx-2 w-full" />

	<!-- Scrollable Box for the Camera/Preview -->
	<div class="flex w-full h-screen overflow-y-auto">
		<div class="container">
			{#if $activeViews.includes("Camera")}
				<CameraView class="my-2 border w-full aspect-square" />
			{/if}

			{#if $activeViews.includes("Preview")}
				<PreviewPanel class="my-2 border w-full aspect-square" />
			{/if}
		</div>
	</div>
</div>