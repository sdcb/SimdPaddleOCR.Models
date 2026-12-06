using System.Reflection;
using System.Security.Cryptography;
using System.Text.Json;
using Xunit;

namespace Sdcb.SimdPaddleOCR.Models.Tests;

/// <summary>
/// Each package must embed exactly the files pinned in models/&lt;name&gt;/: the ONNX whose sha256 is
/// in manifest.json / model.props, inference.yml byte for byte, and the dictionary / labels.
/// </summary>
public class EmbeddedModelTests
{
    static readonly Type[] ModelTypes =
    [
        typeof(Sdcb.SimdPaddleOCR.Models.ArabicV5.ArabicV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.CyrillicV5.CyrillicV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.DevanagariV5.DevanagariV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.DocLayoutV3.DocLayoutV3Model),
        typeof(Sdcb.SimdPaddleOCR.Models.DocLayoutV4.DocLayoutV4Model),
        typeof(Sdcb.SimdPaddleOCR.Models.DocumentUnwarping.DocumentUnwarpingModel),
        typeof(Sdcb.SimdPaddleOCR.Models.EastSlavicV5.EastSlavicV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.EnglishV5.EnglishV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.GreekV5.GreekV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.KoreanV5.KoreanV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.LatinV5.LatinV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.SealDetection.SealDetectionModel),
        typeof(Sdcb.SimdPaddleOCR.Models.TableClassification.TableClassificationModel),
        typeof(Sdcb.SimdPaddleOCR.Models.TableStructure.TableStructureModel),
        typeof(Sdcb.SimdPaddleOCR.Models.TamilV5.TamilV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.TeluguV5.TeluguV5Model),
        typeof(Sdcb.SimdPaddleOCR.Models.ThaiV5.ThaiV5Model),
    ];

    public static TheoryData<string> Models() => new(ModelTypes.Select(t => t.FullName!));

    static Type Find(string fullName) => ModelTypes.Single(t => t.FullName == fullName);
    static string Const(Type t, string name) => (string)t.GetField(name, BindingFlags.Public | BindingFlags.Static)!.GetRawConstantValue()!;
    static T Call<T>(Type t, string name) => (T)t.GetMethod(name, BindingFlags.Public | BindingFlags.Static)!.Invoke(null, null)!;

    static string RepoRoot()
    {
        for (DirectoryInfo? d = new(AppContext.BaseDirectory); d != null; d = d.Parent)
            if (File.Exists(Path.Combine(d.FullName, "SimdPaddleOCR.Models.slnx"))) return d.FullName;
        throw new DirectoryNotFoundException("Repository root (SimdPaddleOCR.Models.slnx) not found.");
    }

    static (string folder, JsonElement manifest) Load(Type t)
    {
        string folder = Path.Combine(RepoRoot(), "models", Const(t, "Name"));
        using FileStream f = File.OpenRead(Path.Combine(folder, "manifest.json"));
        return (folder, JsonDocument.Parse(f).RootElement.Clone());
    }

    static byte[] ReadAll(Stream s)
    {
        using (s)
        {
            MemoryStream m = new();
            s.CopyTo(m);
            return m.ToArray();
        }
    }

    [Theory, MemberData(nameof(Models))]
    public void OnnxMatchesPinnedSha256(string type)
    {
        Type t = Find(type);
        (_, JsonElement manifest) = Load(t);
        string pinned = manifest.GetProperty("source").GetProperty("files").TryGetProperty("inference.onnx", out JsonElement onnx)
            ? onnx.GetProperty("sha256").GetString()!
            : manifest.GetProperty("output").GetProperty("sha256").GetString()!;
        string actual = Convert.ToHexString(SHA256.HashData(ReadAll(Call<Stream>(t, "OpenRead")))).ToLowerInvariant();
        Assert.Equal(pinned, actual);
        Assert.Equal(pinned, Const(t, "Sha256"));
        Assert.Equal(manifest.GetProperty("source").GetProperty("revision").GetString(), Const(t, "SourceRevision"));
    }

    [Theory, MemberData(nameof(Models))]
    public void InferenceConfigIsVerbatim(string type)
    {
        Type t = Find(type);
        (string folder, _) = Load(t);
        Assert.Equal(File.ReadAllBytes(Path.Combine(folder, "inference.yml")), ReadAll(Call<Stream>(t, "OpenInferenceConfig")));
    }

    [Theory, MemberData(nameof(Models))]
    public void DictionaryAndLabelsMatchManifest(string type)
    {
        Type t = Find(type);
        (string folder, JsonElement manifest) = Load(t);

        bool hasDictionary = t.GetMethod("ReadDictionary") != null;
        Assert.Equal(File.Exists(Path.Combine(folder, "dict.txt")), hasDictionary);
        if (hasDictionary)
        {
            string[] entries = Call<string[]>(t, "ReadDictionary");
            Assert.Equal(manifest.GetProperty("dictionary").GetProperty("entries").GetInt32(), entries.Length);
            Assert.All(entries, e => Assert.NotEqual("", e));
            Assert.Equal(File.ReadAllBytes(Path.Combine(folder, "dict.txt")), ReadAll(Call<Stream>(t, "OpenDictionary")));
        }

        PropertyInfo? labels = t.GetProperty("Labels", BindingFlags.Public | BindingFlags.Static);
        // A missing "labels" property means the same as null: the model has no class labels.
        manifest.TryGetProperty("labels", out JsonElement expected);
        Assert.Equal(expected.ValueKind == JsonValueKind.Array, labels != null);
        if (labels != null)
            Assert.Equal(expected.EnumerateArray().Select(x => x.GetString()!), (IReadOnlyList<string>)labels.GetValue(null)!);
    }
}
