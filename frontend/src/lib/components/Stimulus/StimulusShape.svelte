<script lang="ts">
    // Reusable component for rendering the stimulus in both DotPreview and Mirror 
    export let shape: string = "dot"     // "dot" | "stick" = "dot";
    export let radius: number = 0;
    export let width: number = 0;
    export let height: number = 0;
    export let fill: string = "black";
    export let opacity: number = 1;
    export let positionX: number = 0;
    export let positionY: number = 0;
    export let rotation: number = 0;
    
    let dotElement: SVGCircleElement;
    let stickElement: SVGRectElement;
    
    export function getDotElement() {
        return dotElement;
    }
    
    export function getStickElement() {
        return stickElement;
    }

</script>

{#if shape === "dot"}
    <circle
        bind:this={dotElement}
        cx={positionX}
        cy={positionY}
        r={radius}
        fill={fill}
        style={`opacity: ${opacity}`}
    />
{:else if shape === "stick"}
    <rect
        bind:this={stickElement}
        x={positionX - width / 2}
        y={positionY - height / 2}
        width={width}
        height={height}
        fill={fill}
        style={`opacity: ${opacity}`}
        transform={`translate(${positionX}, ${positionY}) rotate(${rotation * 180 / Math.PI}) translate(${-positionX}, ${-positionY})`}
    />
{/if}