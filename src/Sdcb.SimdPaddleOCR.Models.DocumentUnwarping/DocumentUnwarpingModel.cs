using System;
using System.IO;

namespace Sdcb.SimdPaddleOCR.Models.DocumentUnwarping;

/// <summary>
/// Embedded UVDoc (30.2 MB): document image unwarping: flattens curved, folded or perspective-distorted photos of pages.
/// The ONNX is the official PaddlePaddle ONNX export, embedded byte for byte; see <c>manifest.json</c> in the package.
/// </summary>
public static class DocumentUnwarpingModel
{
    /// <summary>Official PaddleOCR model name.</summary>
    public const string Name = PaddleModelInfo.Name;

    /// <summary>Hugging Face repository the model comes from.</summary>
    public const string SourceRepository = PaddleModelInfo.SourceRepository;

    /// <summary>Pinned Hugging Face revision of <see cref="SourceRepository"/>.</summary>
    public const string SourceRevision = PaddleModelInfo.SourceRevision;

    /// <summary>SHA-256 (lowercase hex) of the embedded ONNX file.</summary>
    public const string Sha256 = PaddleModelInfo.Sha256;

    /// <summary>
    /// Opens a new read-only stream over the embedded ONNX model, positioned at the start; reading it
    /// forward once is enough. The caller disposes it.
    /// </summary>
    public static Stream OpenRead() => Open(Name + ".onnx");

    /// <summary>
    /// Opens the official <c>inference.yml</c> (preprocessing, postprocessing and labels), verbatim.
    /// The caller disposes it.
    /// </summary>
    public static Stream OpenInferenceConfig() => Open("inference.yml");

    private static Stream Open(string resource) => typeof(DocumentUnwarpingModel).Assembly.GetManifestResourceStream(
        PaddleModelInfo.ResourcePrefix + resource)
        ?? throw new InvalidOperationException($"Embedded resource {resource} was not found.");
}
